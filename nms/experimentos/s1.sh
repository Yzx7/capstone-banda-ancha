#!/bin/bash
# S1: falla de un enlace del anillo bajo el túnel del video. Corre en la GNS3 VM.
# Video 1 Mbit/s UDP 60 s; a los 20 s se apaga PE-Norte Gi1/0 (primer salto de Tunnel0).
# Mide: trap linkDown en el NMS, cambio de Tunnel0 a la path-option 2 (dinámica) y
# segundos del video con pérdida. Al final restaura y reoptimiza el túnel.
R1=5006
en vid-N sh -c 'pkill -f video-cli.sh; pkill iperf3; true'
en srv-video sh -c 'pkill iperf3; sleep 1; iperf3 -s -D --logfile /var/log/iperf3.log'
N0=$(nms 'sudo cat /var/log/snmptraps.log | wc -l')   # leer luego solo los traps nuevos
sleep 2
en vid-N sh -c 'iperf3 -c 172.20.100.20 -u -b 1M -t 60 -J --get-server-output > /tmp/s1.json 2>&1 &'
T0=$(date +%s.%N)
sleep 20
TS=$(date +%s.%N)
consola $R1 'enable' 'configure terminal' 'interface GigabitEthernet1/0' 'shutdown' 'end' --espera 0.3 >/dev/null
echo "shutdown PE-Norte Gi1/0 a los $(python3 -c "print(round($TS-$T0,1))") s del video"
# esperar a que Tunnel0 quede en la opción dinámica
for i in $(seq 60); do
  E=$(consola $R1 'show mpls traffic-eng tunnels Tunnel0 | include State:' --espera 0.8)
  if echo "$E" | grep -q "path option 2"; then TT=$(date +%s.%N); break; fi
  sleep 0.5
done
echo "Tunnel0 en path-option 2 (dinamica) a los $(python3 -c "print(round($TT-$TS,1))") s del shutdown"
consola $R1 'show mpls traffic-eng tunnels Tunnel0 | include State:|Explicit Route|Oper' --espera 1.5 | grep -v '^PE-Norte'
sleep 45
echo "== traps recibidos por el NMS (snmptrapd):"
nms "sudo tail -n +$((N0+1)) /var/log/snmptraps.log | tr -d '\000'" | grep -aE '^20[0-9-]+ |1\.1\.5\.[34]$|STRING' | head -12
en vid-N cat /tmp/s1.json > /tmp/s1.json
python3 - "$T0" "$TS" <<'EOF'
import json, re, sys
t0, ts = float(sys.argv[1]), float(sys.argv[2])
d = json.load(open("/tmp/s1.json"))
malos = []
for l in d.get("server_output_text", "").splitlines():   # iperf3 3.7: salida del servidor en texto
    m = re.search(r"(\d+\.\d+)-\d+\.\d+\s+sec.*?(\d+)/(\d+) \((\S+)%\)", l)
    if m and "receiver" not in l and float(m.group(4)) > 0:
        malos.append((float(m.group(1)), int(m.group(2)), m.group(4) + " %"))
s = d["end"]["sum"]
print(f"== video 60 s: pérdida total {s['lost_percent']:.2f} % ({s['lost_packets']}/{s['packets']} paquetes)")
print("   segundos con pérdida (seg, paquetes, %):", malos or "ninguno", f"· shutdown en el seg {ts - t0:.1f}")
EOF
# restaurar y volver al camino explícito por P1
consola $R1 'enable' 'configure terminal' 'interface GigabitEthernet1/0' 'no shutdown' 'end' --espera 0.5 >/dev/null
for i in 1 2 3 4 5 6; do      # esperar a que la TE-DB vuelva a ver el enlace y reoptimizar
  sleep 20
  E=$(consola $R1 'mpls traffic-eng reoptimize Tunnel0' 'show mpls traffic-eng tunnels Tunnel0 | include State:' --espera 3 | grep State)
  echo "$E" | grep -q "path option 1" && break
done
echo "tras restaurar:$E"
