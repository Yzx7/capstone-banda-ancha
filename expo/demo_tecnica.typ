// Demo técnica ampliada del Capstone (chuleta para tener al lado). Fuente: demo_tecnica.md
// Compilar (desde expo/): typst compile demo_tecnica.typ
#set document(title: "Demo técnica ampliada — Capstone")
#set page(paper: "a4", margin: (x: 0.75cm, y: 0.7cm), columns: 2,
  footer: context [#set text(6.5pt); Demo técnica · Capstone · Redes de Banda Ancha · salidas reales del 2026-12-08 #h(1fr) #counter(page).display("1 / 1", both: true)])
#set columns(gutter: 0.55cm)
#set text(font: ("Calibri", "Segoe UI"), size: 8.2pt, lang: "es", hyphenate: true)
#set par(justify: true, leading: 0.48em, spacing: 0.55em)
#show raw: set text(font: "Consolas", size: 7.2pt)
#show raw.where(block: true): set par(justify: false)
#show table: set par(justify: false)
#set heading(numbering: none)
#show heading: set text(fill: black)
#show heading.where(level: 1): it => block(above: 0.7em, below: 0.35em, width: 100%,
  fill: luma(225), inset: (x: 3pt, y: 2.5pt), text(size: 9.4pt, weight: "bold", it.body))
#show heading.where(level: 2): it => block(above: 0.6em, below: 0.3em, text(size: 8.9pt, weight: "bold", it.body))
#set list(spacing: 0.4em, indent: 0.2em, body-indent: 0.4em)
// ```tecla = comando que se teclea (caja gris) · ```o = salida real (barra a la izquierda) · ```f = filtro de Wireshark
#show raw.where(lang: "tecla"): it => block(fill: luma(235), stroke: 0.5pt + luma(150), inset: (x: 4pt, y: 3pt),
  radius: 1.5pt, width: 100%, above: 0.4em, below: 0.4em, it)
#show raw.where(lang: "o"): it => block(stroke: (left: 1.6pt + luma(110)), inset: (left: 4pt, y: 1.5pt),
  width: 100%, above: 0.35em, below: 0.4em, text(size: 6.6pt, it))
#show raw.where(lang: "f"): it => block(stroke: 0.6pt + black, inset: (x: 4pt, y: 2.5pt), width: 100%,
  above: 0.35em, below: 0.4em, [*WS* #h(0.3em) #it])
#let di(t) = block(above: 0.45em, below: 0.45em)[«#t»]
#let acc(t) = block(above: 0.35em, below: 0.35em)[▸ #t]

#place(top, scope: "parent", float: true, clearance: 0.4em)[
  #align(center)[#text(size: 12.5pt, weight: "bold")[Demo técnica ampliada — Slowloris detectado y bloqueado por SDN, visto en el cable]\
  #text(size: 8pt)[Redes de Banda Ancha · Capstone · *núcleo T1–T9 ≈ 10 min · con T10 y T11 ≈ 14 min* · todas las salidas son reales (prueba del 2026-12-08, 14:20–14:35)]]
  #v(-0.2em)
  #table(columns: (auto, 1fr, auto, auto, 1fr, auto), inset: (x: 3pt, y: 1.8pt), stroke: 0.4pt + luma(140),
    fill: (_, r) => if r == 0 { luma(220) },
    [*N.º*], [*Bloque*], [*Tiempo*], [*N.º*], [*Bloque*], [*Tiempo*],
    [T1], [Topología en GNS3], [0:45], [T7], [Reacción: detector → ONOS → FLOW_MOD DENY], [1:45],
    [T2], [Plano de control SDN (OVS + ONOS)], [1:15], [T8], [SYN sin respuesta y recuperación], [1:15],
    [T3], [La víctima: Apache de web-1], [0:45], [T9], [Dejar limpio], [0:20],
    [T4], [Scripts: ataque y detector (recortable)], [1:30], [T10], [*Opcional:* vid-N por RSVP-TE (+S1)], [2:00 (+1:00)],
    [T5], [Capturas + lanzar el ataque], [0:45], [T11], [*Opcional:* atk-L2 contra sw-Sur], [2:00],
    [T6], [Slowloris en el cable, web-1 saturado], [1:30], [], [], [],
  )
  #text(size: 7.6pt)[*Dónde:* *VM-1/VM-2* = terminales `ssh gns3-capstone` (atajos `en`, `nms`) · *Consola de X* = GUI → doble clic en el router/switch X; al abrirla, `enable` y `terminal length 0` · *GUI* = GNS3 · *WS* = Wireshark (clic derecho en el enlace → _Start capture_). Caja gris = se teclea (desde el historial, con ↑) · barra = salida real · caja negra = filtro de Wireshark. *Si falta tiempo, se quita en este orden:* S1 → T11 → T10 → T4. Credenciales en pantalla: ONOS `onos/rocks`, Grafana `admin/capstone`.]
]

= T0 · Preparación (30 min antes)
- §0 del guion en verde: ACL vacías, `Timeout 20`, ningún Docker sin interfaces.
- *Ningún enlace capturando* (la lupa en la GUI → _Stop capture_). Hoy había dos olvidadas; una pesaba 82 MB y crecía 8 MB/min.
- GNS3 → _Preferences → Packet capture_: _Automatically start the packet capture application_ marcado.
- Ventanas: GNS3, VM-1, VM-2, Grafana (filas «Servicio web» y «Detector SDN», 15 min, refresco 5 s) y la carpeta `expo/pcap/` (plan B).

= T1 · Topología (GUI · 0:45)
#di[22 nodos en cinco planos: la gestión fuera de banda 132.1.2.0/24 (ONOS, NMS y S-MGMT); la zona Norte SDN con acc-N, tres abonados y atk-N; el núcleo MPLS (PE-Norte, P1, PE-DC y PE-Sur); el centro de datos SDN (dc-1, dc-2, web-1, web-2 y srv-video); y la zona Sur L2 con sw-Sur.]
#acc[Señalar los enlaces que se van a capturar: *acc-N ↔ atk-N* (el ataque) y *acc-N ↔ S-MGMT* (OpenFlow).]

= T2 · Plano de control SDN (VM-1 · 1:15)
#di[acc-N es un Open vSwitch que no decide nada: obedece a ONOS por OpenFlow 1.3, a través de la red de gestión.]
```tecla
en acc-N ovs-vsctl show | grep -A3 "Bridge br0"
```
```o
        Controller "tcp:132.1.2.1:6653"
            is_connected: true
        fail_mode: secure
```
```tecla
en acc-N ovs-ofctl -O OpenFlow13 dump-flows br0 | sed 's/cookie=[^,]*, //; s/send_flow_rem //' | cut -c1-150
```
```o
 n_packets=1736 ... priority=5,ip actions=CONTROLLER:65535
 n_packets=1585 ... priority=40000,arp actions=CONTROLLER:65535
 n_packets=196989 ... priority=10,in_port=2,dl_src=...,dl_dst=... actions=out...
```
#acc[La prioridad 5 manda al controlador lo IP sin flujo (PACKET_IN); la 10 la instala `fwd`. *Aún no hay ningún `drop`.*]
```tecla
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/devices | jq -r '.devices[] | [.id, .available, .annotations.managementAddress] | @tsv'"
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/applications | jq -r '.applications[] | select(.state==\"ACTIVE\") | .name'" | grep -E "fwd|acl|openflow$"
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/hosts | jq -r '.hosts[] | [.ipAddresses[0], .locations[0].elementId, .locations[0].port] | @tsv'"
```
```o
of:0000000000000a01  true  132.1.2.11     (acc-N; dc2 .13, dc1 .12)
org.onosproject.fwd / org.onosproject.openflow / org.onosproject.acl
172.20.1.66    of:0000000000000a01  5
172.20.100.10  of:0000000000000dc1  2
```
#acc[Los 3 switches están arriba; `acl` es la aplicación que va a bloquear; ONOS ya sabe que atk-N cuelga del *puerto 5 de acc-N*.]

= T3 · La víctima: web-1 (VM-1 · 0:45)
```tecla
en web-1 grep -E "^Timeout|^KeepAlive " /etc/apache2/apache2.conf
en web-1 grep MaxRequestWorkers /etc/apache2/mods-enabled/mpm_event.conf
en web-1 sh -c 'curl -s "http://localhost/server-status?auto" | grep -E "^(BusyWorkers|IdleWorkers)"'
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
```o
Timeout 20 · KeepAlive On · MaxRequestWorkers 150
BusyWorkers: 7   IdleWorkers: 68
HTTP 200 en 0.075502 s
```

= T4 · Los scripts (VM-1 · 1:30, recortable)
```tecla
en atk-N grep slowhttptest /usr/local/bin/ataque
```
```o
slowhttptest -H -c "$CON" -r 50 -i 10 -x 24 -p 3 -l "$DUR" \
    -u "http://$OBJ/" -g -o "$REP" > "$OUT" 2>&1 &
```
#acc[`-H` = Slowloris (cabeceras sin terminar) · `-c 400` conexiones a `-r 50`/s · `-i 10`: una cabecera de relleno cada 10 s. Corre en 2.º plano y un bucle imprime cada 5 s las conexiones abiertas (`ss`), hasta Ctrl+C.]
```tecla
nms "grep -v '^#' /etc/default/detector"
nms "sed -n 70,74p /opt/detector/detector.py"
nms "sed -n 123,125p /opt/detector/detector.py"
```
```o
T=5  VIVO=25  D=20  R=50  RESP=2000  N=80  PUERTO=80  MODO=bloquear
        if (edad_cambio >= p["D"] and b / max(life, 1) < p["R"]
                and vuelta.get(k, 0) < p["RESP"]):
            lentos[src] = lentos.get(src, 0) + 1
def bloquear(ip):
    return requests.post(f"{ONOS}/acl/rules", auth=AUTH, timeout=10,
                         json={"srcIp": f"{ip}/32", "action": "DENY"}).status_code
```
#di[Una conexión es lenta si sigue goteando bytes con más de 20 s de vida, a menos de 50 B/s y sin que el servidor le haya respondido 2000 B. Con 80 conexiones lentas de un mismo origen, el detector hace un POST a la API de ACL de ONOS. El detector no toca los switches.]

= T5 · Capturas y ataque (GUI + VM · 0:45)
#acc[GUI: _Start capture_ en *acc-N ↔ atk-N* (abre WS-1) y en *acc-N ↔ S-MGMT* (abre WS-2).]
#acc[VM-2, se deja corriendo: `nms "sudo tail -n 0 -f /var/log/detector/eventos.jsonl"`]
#acc[Ventana del atacante: GUI → doble clic en *atk-N* → en su consola, en primera plana:]
```tecla
ataque
```
#acc[Queda con un latido cada 5 s (segundos + conexiones abiertas con `ss` + servicio en la víctima). Dejarla a la vista; corre hasta `Ctrl+C` en T9. VM-1 libre para T6–T8.]
#di[400 conexiones lentas contra web-1. La consola del atacante confirma que siguen abiertas. Desde ahora, nadie toca nada.]

= T6 · El Slowloris en el cable (WS-1 + VM-1 · 1:30)
```f
ip.src==172.20.1.66 && tcp.len>0 && tcp.len<100
```
#acc[Clic derecho → _Follow → TCP Stream_ (stream 5):]
```o
GET / HTTP/1.1
Host: 172.20.100.10
User-Agent: Mozilla/5.0 ... Referer: https://github.com/shekyan/slowhttptest/
X-lML7hN35AeqIlmDzuI9uHC1: jbnyTBM3MX0tjrojL     ← 14:29:29 (+10 s)
X-G: KduBuBfanc                                   ← 14:29:39 (+10 s)
X-l4LmcgCTzILeM3qsxaBQ: F2RbW2JFrJojSQBzQT        ← 14:29:49 (+10 s)
HTTP/1.1 408 Request Timeout                      ← Apache se rinde a los ~40 s
```
#di[La petición nunca termina: le falta la línea en blanco final. Cada 10 s llega una cabecera falsa `X-…` de 20 a 60 bytes. Al atacante no le cuesta nada; a web-1 le ocupa un worker.]
```tecla
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
en web-1 sh -c 'curl -s "http://localhost/server-status?auto" | grep -E "^(BusyWorkers|IdleWorkers|ConnsTotal)"'
```
```o
HTTP 000 en 9.999894 s
BusyWorkers: 71   IdleWorkers: 79   ConnsTotal: 191
```
```f
openflow_v4.type == 10 || openflow_v4.type == 14
```
```o
OFPT_FLOW_MOD  ADD  Priority 10   (frame 60)
  Match: IN_PORT=5 IPv4 TCP 172.20.1.66 → 172.20.100.10  TCP_SRC=57102 TCP_DST=80
  APPLY_ACTIONS → OUTPUT 1
```
#acc[Cada conexión nueva = 1 PACKET_IN + 1 FLOW_MOD. En los primeros 20 s: *809 PACKET_IN y 777 FLOW_MOD*. Esos contadores por conexión son los que lee el detector. En Grafana, la fila «Servicio web».]

= T7 · La reacción automática (VM-2 + VM-1 + WS-2 · 1:45)
```o
{"hora": "14:29:46", "evento": "sospecha", "origen": "172.20.1.66", "lentos": 317, "vivos": 406}
{"hora": "14:29:46", "evento": "bloqueo", "origen": "172.20.1.66", "lentos": 317, "vivos": 406, "http": 201}
```
#di[El ataque empezó a las 14:29:18. A los 28 s el detector vio 317 conexiones lentas, más que el umbral de 80, y ONOS aceptó la regla: HTTP 201.]
```tecla
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/acl/rules"
en acc-N ovs-ofctl -O OpenFlow13 dump-flows br0 | grep drop
```
```o
{"aclRules":[{"id":"0x1","srcIp":"172.20.1.66/32","action":"DENY"}]}
cookie=0x6e0000e9cb9980, duration=69.554s, n_packets=5816 ... priority=30000,ip,nw_src=172.20.1.66 actions=drop
   (15 s después)                duration=84.939s, n_packets=6529 ...
```
#acc[Flujo `drop` de *prioridad 30000* (por encima de fwd = 10); `n_packets` sube: los paquetes del atacante mueren en el borde.]
```f
openflow_v4.flowmod.priority == 30000
```
```o
frame 4882 · 14:29:46.377 · 132.1.2.1 → 132.1.2.11
OFPT_FLOW_MOD  Cookie 0x006e0000e9cb9980  OFPFC_ADD  Priority 30000  idle 0 hard 0
Match: ETH_TYPE=IPv4, IPV4_SRC=172.20.1.66     (sin instrucciones → descartar)
```
#di[Este es el mensaje con el que ONOS ordenó descartar al atacante: la misma cookie que en dump-flows. Un flujo sin acciones descarta.]
#acc[Opcional: `openflow_v4.type == 18 || openflow_v4.type == 19` → MULTIPART de estadísticas (FLOW, PORT_STATS, TABLE…), unos 8 cada 10 s. En Grafana, la fila «Detector SDN» cruza el umbral 80 y el panel de bloqueos se pone en 1.]

= T8 · Después del bloqueo (WS-1 + VM-1 · 1:15)
```f
tcp.flags.syn==1 && ip.addr==172.20.1.66
```
```o
10177  75.02  172.20.1.66 → 172.20.100.10  41164 → 80 [SYN]
10180  76.05  [TCP Retransmission] 41164 → 80 [SYN]          ← nunca hay SYN,ACK
```
#table(columns: 3, inset: (x: 3pt, y: 1.5pt), stroke: 0.4pt + luma(140), fill: (_, r) => if r == 0 { luma(220) },
  [*Ventana*], [*SYN de atk-N*], [*SYN,ACK a atk-N*],
  [0–10 s], [348], [346], [10–20 s], [56], [58], [20–30 s], [2], [2], [30–120 s (bloqueado)], [3–7 cada 10 s], [*0*])
#di[El atacante sigue intentando y el borde se traga sus paquetes. Lo que todavía va hacia él son los 408 y las retransmisiones de web-1: la regla bloquea lo que sale del atacante.]
```tecla
en atk-N sh -c 'sed "s/\x1b\[[0-9;]*m//g" /root/ataques/ultimo.out' | grep -E "status on|^connected|service available" | tail -3
```
```o
15th second: connected=400 · 45th: 257 (closed 143) · 105th: 54 (closed 346) · service available: NO
```
```tecla
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
```o
HTTP 200 en 0.370511 s     ← 14:31:11, ~85 s después del bloqueo · BusyWorkers 14, Idle 136
```

= T9 · Dejar limpio (0:20)
#acc[En la consola del atacante: `Ctrl+C` → imprime `detenido a los Xs` y para slowhttptest.]
```tecla
en atk-N pkill slowhttptest     # por si quedó algo suelto
nms "curl -s -u onos:rocks -X DELETE http://132.1.2.1:8181/onos/v1/acl/rules -w 'DELETE %{http_code}\n'"
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/acl/rules"
```
```o
DELETE 204
{"aclRules":[]}
```
#acc[GUI: _Stop capture_ en los dos enlaces.]

= T10 · Opcional: vid-N por el túnel RSVP-TE (2:00)
#di[vid-N manda un video simulado de 1 Mbit/s por UDP a srv-video, todo el tiempo. Entre PE-Norte y PE-DC va por un túnel RSVP-TE que reserva 1,5 Mbit/s y pasa por P1.]
#acc[GUI: _Start capture_ en *PE-Norte ↔ P1*.]
#acc[*Ojo: la etiqueta cambia* cada vez que el túnel se vuelve a señalizar (S1, reoptimize). Salidas del 8-dic = 17; desde el 11-dic = *16*. Decir la que muestre `OutLabel`.]
#acc[Consola de *PE-Norte* (GUI → doble clic):]
```tecla
enable
terminal length 0
show mpls traffic-eng tunnels brief | include VIDEO
show ip route 172.20.100.20
show mpls traffic-eng tunnels Tunnel0 | include State:|Explicit Route|OutLabel
show ip rsvp reservation
```
```o
VIDEO PE-Norte -> PE-DC (srv...  10.255.255.3   -      Gi1/0   up/up
  * directly connected, via Tunnel0
    State: explicit path option 1 is active
  OutLabel : GigabitEthernet1/0, 17
      Explicit Route: 10.0.12.2 10.0.23.1 10.0.23.2 10.255.255.3
10.255.255.3  10.255.255.1  0 0 15  10.0.12.2  Gi1/0  SE LOAD 1500K
```
#acc[Consola de *P1* (GUI → doble clic):]
```tecla
enable
terminal length 0
show mpls forwarding-table
```
#acc[En VM-1:]
```tecla
en srv-video tail -3 /var/log/iperf3.log
```
```o
17     Pop Label     10.255.255.1 0 [15]   6838376892    Gi2/0      10.0.23.2
[ 21] 2767.00-2768.00 sec   120 KBytes   985 Kbits/sec  2.249 ms  0/85 (0%)
```
```f
mpls        ·        rsvp
```
```o
MPLS Label 17, Exp 0, TTL 63 → 172.20.1.30 → 172.20.100.20 UDP 5201 (1494 B)
10.0.12.2 → 10.0.12.1        RSVP RESV  Destination 10.255.255.3, Tunnel ID 0, LSP ID 15
10.255.255.1 → 10.255.255.3  RSVP PATH  Destination 10.255.255.3, Tunnel ID 0, LSP ID 15
```
#di[En el cable, el video lleva la etiqueta que vimos en la tabla. RSVP refresca la reserva cada ~30 s con PATH de ida y RESV de vuelta. Llegan 1 Mbit/s con jitter de ~2,5 ms y 0 % de pérdida.]

== S1 · Opcional: corte bajo el túnel (+1:00)
#acc[Consola de *PE-Norte* (GUI → doble clic):]
```tecla
configure terminal
interface GigabitEthernet1/0
shutdown
end
show mpls traffic-eng tunnels Tunnel0 | include State:|Explicit Route|OutLabel
```
#acc[En VM-1:]
```tecla
en srv-video sh -c 'grep -E "\(([1-9][0-9]*(\.[0-9]+)?)%\)" /var/log/iperf3.log | tail -2'
nms "sudo tr -d '\000' < /var/log/snmptraps.log" | grep -a -A3 "1\.1\.5\.3$" | tail -4
```
```o
%LDP-5-NBRCHG: LDP Neighbor 10.255.255.2:0 (1) is DOWN
    State: dynamic path option 2 is active
  OutLabel : GigabitEthernet2/0, 23    (vía PE-Sur: 10.0.14.2 10.0.34.2 ...)
[ 21] 2825.00-2826.00 sec  62.2 KBytes  510 Kbits/sec  3.790 ms  42/86 (49%)
OID: ...1.1.5.3 (linkDown) · STRING: "GigabitEthernet1/0"
```
#acc[El túnel se reencamina solo; el video pierde *un solo segundo a medias* (~0,5 s); el NMS recibe el trap linkDown.]
*Restaurar (obligatorio).* Esperar ~30 s y repetir la reoptimización hasta que diga _explicit path option 1_ en los dos túneles:
#acc[Consola de *PE-Norte* (GUI → doble clic):]
```tecla
configure terminal
interface GigabitEthernet1/0
no shutdown
end
mpls traffic-eng reoptimize Tunnel0
show mpls traffic-eng tunnels Tunnel0 | include State:
```
#acc[Consola de *PE-DC* (GUI → doble clic):]
```tecla
enable
mpls traffic-eng reoptimize Tunnel1
show mpls traffic-eng tunnels Tunnel1 | include State:
```
#acc[No usar `te.sh` ni `s1.sh` en vivo: matan el rol de video de vid-N y no lo vuelven a levantar.]

= T11 · Opcional: atk-L2 contra sw-Sur (2:00)
#acc[GUI: _Start capture_ en *sw-Sur ↔ atk-L2*.]
#acc[En VM-1:]
```tecla
en atk-L2 ataque-l2 arp --segundos 12
en usu-S1 sh -c 'ping -c1 -W1 172.20.2.1 >/dev/null; ip neigh show 172.20.2.1'
```
#acc[Consola de *sw-Sur* (GUI → doble clic):]
```tecla
enable
terminal length 0
show ip arp inspection statistics vlan 10
show logging | include SW_DAI
```
```o
{"ataque": "arp", "tramas": 24, "atacante": "02:42:5e:3c:9f:00", ...}
172.20.2.1 dev eth0 lladdr ca:04:56:ae:00:08 REACHABLE        ← MAC real del gateway
   10      72 Forwarded    24 Dropped    24 ACL Drops
%SW_DAI-4-ACL_DENY: 2 Invalid ARPs (Res) on Gi0/3, vlan 10.([0242.5e3c.9f00/172.20.2.1/...])
```
```f
arp.opcode==2 && eth.src==02:42:5e:3c:9f:00
```
```o
02:42:5e:3c:9f:00 → 02:42:9f:c8:6c:00  ARP  172.20.2.1 is at 02:42:5e:3c:9f:00
02:42:5e:3c:9f:00 → ca:04:56:ae:00:08  ARP  172.20.2.11 is at 02:42:5e:3c:9f:00
```
#acc[En VM-1:]
```tecla
en atk-L2 ataque-l2 macflood --tramas 1000
```
#acc[Consola de *sw-Sur* (GUI → doble clic):]
```tecla
show port-security interface Gi0/3
show logging | include PORT_SECURITY
show interfaces status | include Gi0/3
```
```o
Port Status : Secure-up · Violation Mode : Restrict · Maximum MAC Addresses : 1
Security Violation Count   : 1000
%PORT_SECURITY-2-PSECURE_VIOLATION: ... MAC address 0285.818f.2007 on port GigabitEthernet0/3.
Gi0/3     ACCESO atk-L2      connected    10
```
#acc[A0, el hallazgo más grave (salto a la red de gestión):]
```tecla
en atk-L2 sh -c 'ip addr add 132.1.2.250/24 dev eth0; curl -s -m 6 -o /dev/null -w "API ONOS: HTTP %{http_code}\n" -u onos:rocks http://132.1.2.1:8181/onos/v1/devices; ping -c2 -W1 132.1.2.1 | tail -2; ip addr del 132.1.2.250/24 dev eth0'
```
```o
API ONOS: HTTP 000
2 packets transmitted, 0 received, 100% packet loss
```
```f
arp.dst.proto_ipv4==132.1.2.1        → «Who has 132.1.2.1? Tell 132.1.2.250» sin respuesta
```
#di[Antes de endurecer, desde este puerto se llegaba a la API de ONOS, y quien controla ONOS controla la red SDN. Ahora el puerto está en la VLAN 10 de datos y la gestión va en la VLAN 99: ni siquiera resuelve el ARP. Además, sw-Sur avisa al NMS: cada mensaje DAI o PORT_SECURITY llega como trap SNMPv3.]
```tecla
en usu-S1 curl -s -m 10 -o /dev/null -w "usu-S1 HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
en lento-S curl -s -m 20 -o /dev/null -w "lento-S HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
```o
usu-S1 HTTP 200 en 0.066886 s · lento-S HTTP 200 en 0.719256 s
```
#acc[*No lanzar `bpdu` en vivo:* BPDU Guard deja Gi0/3 en err-disabled unos 30 s.]

= Plan B · pcaps de respaldo en `expo/pcap/`
#table(columns: (auto, auto, 1fr), inset: (x: 3pt, y: 1.5pt), stroke: 0.4pt + luma(140), fill: (_, r) => if r == 0 { luma(220) },
  [*Archivo*], [*Bloque*], [*Filtros*],
  [`slowloris_atk-N_acc-N`], [T6, T8], [`tcp.stream eq 5` + Follow · `tcp.flags.syn==1 && ip.addr==172.20.1.66`],
  [`openflow_acc-N_gestion`], [T6, T7], [`openflow_v4.flowmod.priority == 30000` (frame 4882) · `openflow_v4.type == 14`],
  [`vid_mpls_rsvp_PE-Norte-P1`], [T10], [`mpls` · `rsvp`],
  [`atkL2_arp_macflood_A0`], [T11], [`arp.opcode==2 && eth.src==02:42:5e:3c:9f:00` · `arp.dst.proto_ipv4==132.1.2.1`],
)
*Si algo falla (15 s y al plan B, sin depurar delante del profe):* si Wireshark no se abre, el pcap de respaldo; si un Docker no tiene interfaces, Stop/Start del nodo; si no aparece el bloqueo, `nms "systemctl is-active detector"`.
