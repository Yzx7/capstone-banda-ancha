#!/bin/bash
# Experimentos de ingeniería de tráfico (Capa 2). Corre en la GNS3 VM (atajos en/consola).
#   te.sh T0   # video solo (1 Mbit/s UDP), por el túnel
#   te.sh T1   # SIN TE: se quitan las /32 al túnel -> el video sigue al IGP por el tramo
#              # estrecho de 2 Mbit/s, compartido con 3 Mbit/s de carga (usu-N2 -> web-2)
#   te.sh T2   # CON TE: misma carga; el video va por Tunnel0/1 (vía P1, 1,5 Mbit/s RSVP)
# Resultado: /tmp/te_<EXP>.json (iperf3 del video) y un resumen en pantalla.
EXP=$1
R1=5006; R3=5008           # consolas de PE-Norte y PE-DC
sin_te() {
  consola $R1 'enable' 'configure terminal' 'no ip route 172.20.100.20 255.255.255.255 Tunnel0' 'end' --espera 1 >/dev/null
  consola $R3 'enable' 'configure terminal' 'no ip route 172.20.1.30 255.255.255.255 Tunnel1' 'end' --espera 1 >/dev/null
}
con_te() {
  consola $R1 'enable' 'configure terminal' 'ip route 172.20.100.20 255.255.255.255 Tunnel0' 'end' --espera 1 >/dev/null
  consola $R3 'enable' 'configure terminal' 'ip route 172.20.1.30 255.255.255.255 Tunnel1' 'end' --espera 1 >/dev/null
}
# estado limpio: sin el video continuo del rol, servidores iperf3 libres
en vid-N sh -c 'pkill -f video-cli.sh; pkill iperf3; true'
en srv-video sh -c 'pkill iperf3; sleep 1; iperf3 -s -D --logfile /var/log/iperf3.log'
en web-2 sh -c 'pkill iperf3; sleep 1; iperf3 -s -D'
case $EXP in T1) sin_te ;; *) con_te ;; esac
sleep 3
echo "== $EXP · camino del video:"; en vid-N traceroute -n -w1 -q1 172.20.100.20 | tail -n +2
# el video arranca primero (su canal de control TCP se establece con la red libre) y la
# congestión llega 3 s después, mientras el flujo ya está en curso
en vid-N sh -c "iperf3 -c 172.20.100.20 -u -b 1M -t 30 -J > /tmp/te_$EXP.json 2>&1 &"
if [ "$EXP" != "T0" ]; then
  sleep 3
  en usu-N2 sh -c 'pkill iperf3; rm -f /tmp/carga.txt; iperf3 -c 172.20.100.11 -u -b 3M -t 25 --forceflush > /tmp/carga.txt 2>&1 &'
  sleep 2
  en usu-N2 sh -c 'pgrep -x iperf3 >/dev/null && echo "== carga 3 Mbit/s activa (usu-N2 -> web-2)" || { echo "!! la carga no arrancó"; cat /tmp/carga.txt; }'
fi
sleep 40
en vid-N cat /tmp/te_$EXP.json > /tmp/te_$EXP.json
python3 - "$EXP" <<'EOF'
import json, sys
e = sys.argv[1]
d = json.load(open(f"/tmp/te_{e}.json"))
if "error" in d:
    sys.exit(f"!! iperf3 del video falló: {d['error']}")
s = d["end"]["sum"]
print(f"== {e} · video 1 Mbit/s UDP, 30 s: pérdida {s['lost_percent']:.2f} % "
      f"({s['lost_packets']}/{s['packets']} paquetes) · jitter {s['jitter_ms']:.2f} ms")
EOF
[ "$EXP" != "T0" ] && en usu-N2 sh -c 'grep -E "receiver" /tmp/carga.txt | tail -1' | sed 's/^ *\[ *[0-9]*\] */== carga recibida: /'
con_te     # deja la red como estaba (con TE)
