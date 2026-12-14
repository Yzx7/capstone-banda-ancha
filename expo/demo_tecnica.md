# Demo técnica ampliada — Capstone (sustentación 2026-12-08)

Reemplaza o amplía la demo D1–D6 de `guion.md` §18 con un recorrido de laboratorio real:
configuración de los nodos, los scripts, Wireshark en el cable y los logs de reacción.
**Todas las salidas que aparecen aquí son reales**: se probaron el 2026-12-08 entre las 14:20 y las 14:35
(hora de Lima) contra `Capstone-Hibrida` encendido, y se recortaron a lo relevante.

| Bloque | Qué | Tiempo | ¿Opcional? |
|---|---|---|---|
| T0 | Preparación (antes de que llame el profe) | — | — |
| T1 | Recorrido de la topología en GNS3 | 0:45 | no |
| T2 | Plano de control SDN antes del ataque (OVS + ONOS) | 1:15 | no |
| T3 | La víctima: Apache de web-1 | 0:45 | no |
| T4 | Los scripts: ataque y detector | 1:30 | recortable a 0:45 |
| T5 | Abrir las capturas y lanzar el ataque | 0:45 | no |
| T6 | El Slowloris en el cable (Wireshark) y web-1 saturado | 1:30 | no |
| T7 | La reacción: detector → ONOS → FLOW_MOD DENY → acc-N | 1:45 | no |
| T8 | Después del bloqueo: SYN sin respuesta y recuperación | 1:15 | no |
| T9 | Dejar limpio | 0:20 | no |
| T10 | vid-N: video por el túnel RSVP-TE (y corte S1) | 2:00 (+1:00 con S1) | **sí** |
| T11 | atk-L2: ARP spoofing, MAC flooding y A0 contra sw-Sur | 2:00 | **sí** |

**Núcleo (T1–T9): ≈ 9:50.** Con T10 y T11: ≈ 14 min (≈ 15 min con S1). Si falta tiempo, se recorta
en este orden: S1 → T11 → T10 → T4 (solo `/etc/default/detector` y la condición `if`).

**Dónde se corre cada cosa.**
- **VM** = terminal con `ssh gns3-capstone` (los atajos `en` y `nms` ya están en el bashrc).
- **Consola de X** = en la GUI, doble clic en el router o switch X y teclear los comandos IOS tal cual, uno por línea.
  Al abrir cada consola por primera vez: `enable` y `terminal length 0` (para que no se corte con `--More--`).
  Se pueden abrir dos: **VM-1** para los comandos y **VM-2** para el `tail -f` del detector.
- **GUI** = GNS3 con el proyecto abierto.
- **WS** = Wireshark, que GNS3 abre al iniciar la captura de un enlace.

Credenciales que aparecen en pantalla: ONOS `onos/rocks` y Grafana `admin/capstone`.

---

## T0 · Preparación (30 min antes; Gerson)

1. Haz el §0 del guion: checklist en verde, reglas ACL vacías, `Timeout 20` en web-1 y ningún Docker sin interfaces.
2. **Ningún enlace capturando.** Si en la GUI un enlace tiene la lupa, clic derecho → *Stop capture*.
   Hoy había dos capturas olvidadas: una de ellas ya pesaba 82 MB y crecía 8 MB por minuto.
3. GNS3 → *Edit → Preferences → Packet capture*: deja marcado *Automatically start the packet capture
   application* (así se abre Wireshark solo).
4. Deja preparadas las ventanas: GNS3, VM-1 y VM-2 con letra grande, Grafana (filas «Servicio web» y
   «Detector SDN», *Last 15 minutes*, refresco 5 s) y la carpeta `expo/pcap/` (es el plan B).
5. En VM-1, carga el historial con los comandos de VM de T2–T11 en orden, para recuperarlos con ↑. Los comandos IOS de las consolas de routers y switches se teclean a mano.

---

## T1 · Recorrido de la topología (GUI · 0:45)

**Decir:** «Son 22 nodos en cinco planos. Arriba está la gestión fuera de banda, la 132.1.2.0/24: ONOS, el
NMS y la interfaz de gestión de cada switch y router cuelgan de S-MGMT. A la izquierda, la zona Norte SDN,
con el switch acc-N, tres abonados y el atacante atk-N. Al centro, el núcleo MPLS: PE-Norte, P1, PE-DC y
PE-Sur. A la derecha, el centro de datos SDN, con dc-1, dc-2, web-1, web-2 y srv-video. Abajo, la zona Sur
L2 con sw-Sur, que es un Cisco IOSvL2.»

**Señalar:** los dos enlaces que se van a capturar, que son **acc-N ↔ atk-N** (por donde entra el ataque)
y **acc-N ↔ S-MGMT** (el canal OpenFlow con ONOS).

---

## T2 · El plano de control SDN antes del ataque (VM-1 · 1:15)

**Decir:** «acc-N es un Open vSwitch que no decide nada por sí mismo: obedece a ONOS por OpenFlow 1.3, a
través de la red de gestión.»

```
en acc-N ovs-vsctl show | grep -A3 "Bridge br0"
```
```
    Bridge br0
        Controller "tcp:132.1.2.1:6653"
            is_connected: true
        fail_mode: secure
```
**Señalar:**
- el controlador es ONOS, en la 132.1.2.1, por el puerto 6653 de OpenFlow, e `is_connected: true`;
- `fail_mode: secure` significa que, si se cae el controlador, el switch no reenvía «a ciegas».

```
en acc-N ovs-ofctl -O OpenFlow13 dump-flows br0 | sed 's/cookie=[^,]*, //; s/send_flow_rem //' | cut -c1-150
```
```
 ..., n_packets=0, ..., priority=40000,dl_type=0x88cc actions=CONTROLLER:65535,clear_actions
 ..., n_packets=1736, ..., priority=5,ip actions=CONTROLLER:65535,clear_actions
 ..., n_packets=1585, ..., priority=40000,arp actions=CONTROLLER:65535,clear_actions
 ..., n_packets=196989, ..., priority=10,in_port=2,dl_src=02:42:aa:39:53:00,dl_dst=ca:01:56:54:00:08 actions=out...
```
**Señalar:**
- la regla de prioridad 5 manda al controlador todo lo IP que no tenga flujo (`PACKET_IN`);
- las de prioridad 10 son los flujos que instaló la aplicación `fwd`;
- **todavía no hay ninguna regla `drop`.**

```
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/devices | jq -r '.devices[] | [.id, .available, .annotations.managementAddress] | @tsv'"
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/applications | jq -r '.applications[] | select(.state==\"ACTIVE\") | .name'" | grep -E "fwd|acl|openflow$"
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/hosts | jq -r '.hosts[] | [.ipAddresses[0], .locations[0].elementId, .locations[0].port] | @tsv'"
```
```
of:0000000000000a01	true	132.1.2.11
of:0000000000000dc2	true	132.1.2.13
of:0000000000000dc1	true	132.1.2.12
org.onosproject.fwd
org.onosproject.openflow
org.onosproject.acl
172.20.1.66	of:0000000000000a01	5
172.20.100.10	of:0000000000000dc1	2
...
```
**Señalar:**
- los 3 switches (acc-N = `a01`, dc-1, dc-2) están disponibles y se gestionan por su IP de gestión;
- `fwd` reenvía y `acl` es la aplicación que va a bloquear;
- ONOS ya sabe que el atacante 172.20.1.66 cuelga del **puerto 5 de acc-N**, que es donde se va a cortar.

*(Opcional: la GUI de ONOS en `:8181/onos/ui` muestra lo mismo en gráfico.)*

---

## T3 · La víctima: Apache en web-1 (VM-1 · 0:45)

**Decir:** «web-1 tiene un Apache 2.4 normal, con un máximo de 150 workers. El Timeout lo dejamos en 20 s para
que la recuperación se vea en la demo.»

```
en web-1 grep -E "^Timeout|^KeepAlive " /etc/apache2/apache2.conf
en web-1 grep MaxRequestWorkers /etc/apache2/mods-enabled/mpm_event.conf
en web-1 sh -c 'curl -s "http://localhost/server-status?auto" | grep -E "^(BusyWorkers|IdleWorkers)"'
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
```
Timeout 20
KeepAlive On
	MaxRequestWorkers	  150
BusyWorkers: 7
IdleWorkers: 68
HTTP 200 en 0.075502 s
```
**Señalar:** con 7 workers ocupados el servicio está sano, y el abonado usu-N1 recibe respuesta en 75 ms.

---

## T4 · Los scripts (VM-1 · 1:30; recortable)

**Decir:** «El ataque es slowhttptest en modo Slowloris. El script `ataque` lo lanza y muestra un latido en pantalla.»
```
en atk-N grep slowhttptest /usr/local/bin/ataque
```
```
slowhttptest -H -c "$CON" -r 50 -i 10 -x 24 -p 3 -l "$DUR" \
    -u "http://$OBJ/" -g -o "$REP" > "$OUT" 2>&1 &
```
**Señalar:**
- `-H` es Slowloris: cabeceras sin terminar;
- `-c 400` conexiones, abiertas a `-r 50` por segundo;
- `-i 10`: una cabecera de relleno cada 10 s, de hasta `-x 24` bytes;
- corre en segundo plano y un bucle imprime cada 5 s cuántas conexiones mantiene (medidas con `ss`), hasta Ctrl+C.

**Decir:** «El detector corre en el NMS. Cada 5 s le pide a ONOS sus flujos, porque `fwd` crea un flujo por cada
conexión TCP, y aplica la firma *low-and-slow*.»
```
nms "grep -v '^#' /etc/default/detector"
nms "sed -n 70,74p /opt/detector/detector.py"
nms "sed -n 123,125p /opt/detector/detector.py"
```
```
T=5  VIVO=25  D=20  R=50  RESP=2000  N=80  PUERTO=80  MODO=bloquear
        # firma low-and-slow: SIGUE mandando bytes con la conexión ya vieja (>= D s),
        # a muy baja tasa y sin que el servidor le haya respondido nada
        if (edad_cambio >= p["D"] and b / max(life, 1) < p["R"]
                and vuelta.get(k, 0) < p["RESP"]):
            lentos[src] = lentos.get(src, 0) + 1
def bloquear(ip):
    return requests.post(f"{ONOS}/acl/rules", auth=AUTH, timeout=10,
                         json={"srcIp": f"{ip}/32", "action": "DENY"}).status_code
```
**Señalar:** una conexión cuenta como *lenta* si cumple tres condiciones a la vez:
1. sigue goteando bytes con más de 20 s de vida;
2. su tasa media es menor de 50 B/s;
3. el servidor le ha devuelto menos de 2000 B.

Cuando un mismo origen acumula 80 conexiones lentas, el detector manda **un POST a la API de ACL de ONOS**.
El detector no toca los switches: es ONOS quien instala la regla.

---

## T5 · Abrir las capturas y lanzar el ataque (GUI + VM · 0:45)

1. **GUI:** clic derecho en el enlace **acc-N ↔ atk-N** → *Start capture* → OK. Se abre **WS-1**.
2. **GUI:** clic derecho en **acc-N ↔ S-MGMT** → *Start capture* → OK. Se abre **WS-2**.
3. **VM-2** (se deja corriendo a la vista):
   ```
   nms "sudo tail -n 0 -f /var/log/detector/eventos.jsonl"
   ```
4. **Ventana del atacante** — en la GUI, doble clic en **atk-N** para abrir su consola y lanza el ataque en primera plana:
   ```
   ataque
   ```
   La consola queda mostrando un **latido cada 5 s** con los segundos transcurridos y las conexiones que mantiene abiertas (`ss`), y el estado del servicio en la víctima. **Déjala a la vista y no la cierres:** corre hasta que la pares con **Ctrl+C** en T9. Así sabes en todo momento que el ataque sigue vivo, y **VM-1 queda libre** para T6–T8.
   > Si no se puede abrir la consola del nodo, desde VM-1: `en atk-N pkill slowhttptest` para parar, y el ataque se puede lanzar con `en atk-N sh -c "setsid ataque >/root/ataques/demo.log 2>&1 &"` (sin latido a la vista).

**Decir:** «Desde atk-N lanzamos 400 conexiones lentas contra web-1. La consola del atacante nos dice que siguen abiertas. Desde ahora, nadie toca nada.»

*(Las capturas también se pueden abrir por la API: `POST /v2/projects/{pid}/links/{lid}/start_capture`. Así se
sacaron los pcaps de respaldo.)*

---

## T6 · El Slowloris en el cable y web-1 saturado (WS-1 + VM-1 · 1:30)

**WS-1**, filtro:
```
ip.src==172.20.1.66 && tcp.len>0 && tcp.len<100
```
Luego, en un paquete cualquiera: clic derecho → *Follow → TCP Stream*. Resultado real (stream 5):
```
GET / HTTP/1.1
Host: 172.20.100.10
User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10.9; rv:27.0) ...
Referer: https://github.com/shekyan/slowhttptest/
X-lML7hN35AeqIlmDzuI9uHC1: jbnyTBM3MX0tjrojL        ← 14:29:29 (+10 s)
X-G: KduBuBfanc                                      ← 14:29:39 (+10 s)
X-l4LmcgCTzILeM3qsxaBQ: F2RbW2JFrJojSQBzQT           ← 14:29:49 (+10 s)
HTTP/1.1 408 Request Timeout                         ← Apache se rinde a los ~40 s
```
**Decir:** «La petición nunca termina: le falta la línea en blanco final, el `\r\n\r\n`. Cada 10 segundos llega una
cabecera falsa `X-…` de unos 20 a 60 bytes, justo antes de que Apache corte. Esa conexión le cuesta al atacante
casi nada, pero a web-1 le ocupa un worker.»

*(Si en la columna Info sale «GET / HTTP/1.1 [TCP PDU reassembled]», es porque Wireshark reensambla; el *Follow*
muestra el texto real.)*

**VM-1, a los ~20 s:**
```
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
en web-1 sh -c 'curl -s "http://localhost/server-status?auto" | grep -E "^(BusyWorkers|IdleWorkers|ConnsTotal)"'
```
```
HTTP 000 en 9.999894 s
BusyWorkers: 71
IdleWorkers: 79
ConnsTotal: 191
```
**Señalar:**
- el abonado legítimo ya no es atendido: `000`, caduca a los 10 s;
- Apache tiene 191 conexiones abiertas, y el atacante tenía 400 conectadas a los 15 s (ver el log en T8);
- en Grafana, la fila «Servicio web» muestra cómo saltan los workers y el tiempo de respuesta.

**WS-2**, para ver el plano de control durante la avalancha. Filtro:
```
openflow_v4.type == 10 || openflow_v4.type == 14
```
**Decir:** «Cada conexión nueva del atacante es un `PACKET_IN` a ONOS, y ONOS contesta con un `FLOW_MOD` por conexión.»

Ejemplo real (frame 60):
```
OFPT_FLOW_MOD (14)  Command: OFPFC_ADD  Priority: 10
  Match: IN_PORT=5  ETH_TYPE=IPv4  IP_PROTO=TCP  IPV4_SRC=172.20.1.66  IPV4_DST=172.20.100.10
         TCP_SRC=57102  TCP_DST=80
  OFPIT_APPLY_ACTIONS → OUTPUT port 1
```
En los primeros 20 s hubo **809 PACKET_IN y 777 FLOW_MOD**; esos contadores por conexión son los que lee el
detector.

---

## T7 · La reacción automática (VM-2 + VM-1 + WS-2 · 1:45)

**VM-2** (lo imprime solo):
```
{"hora": "14:29:46", "evento": "sospecha", "origen": "172.20.1.66", "lentos": 317, "vivos": 406}
{"hora": "14:29:46", "evento": "bloqueo", "origen": "172.20.1.66", "lentos": 317, "vivos": 406, "http": 201}
```
**Decir:** «El ataque empezó a las 14:29:18. **A los 28 segundos** el detector vio 317 conexiones lentas de
172.20.1.66, más que el umbral de 80, y ONOS aceptó la regla: HTTP 201.»

**VM-1:**
```
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/acl/rules"
en acc-N ovs-ofctl -O OpenFlow13 dump-flows br0 | grep drop
```
```
{"aclRules":[{"id":"0x1","srcIp":"172.20.1.66/32","action":"DENY"}]}
 cookie=0x6e0000e9cb9980, duration=69.554s, table=0, n_packets=5816, n_bytes=565021, send_flow_rem priority=30000,ip,nw_src=172.20.1.66 actions=drop
```
A los 15 s, el mismo comando:
```
 cookie=0x6e0000e9cb9980, duration=84.939s, ... n_packets=6529, n_bytes=649129, ... priority=30000,ip,nw_src=172.20.1.66 actions=drop
```
**Señalar:**
- la regla de ONOS se convirtió en un flujo `drop` de **prioridad 30000** en acc-N, por encima de los de `fwd` (10);
- `n_packets` sube de 5816 a 6529: el atacante sigue enviando y sus paquetes mueren en el borde, sin llegar al núcleo.

**WS-2**, filtro:
```
openflow_v4.flowmod.priority == 30000
```
Resultado real: **un solo paquete**, el frame 4882 a las 14:29:46.377 (de 132.1.2.1 a 132.1.2.11).
```
OFPT_FLOW_MOD (14)  Cookie: 0x006e0000e9cb9980  Command: OFPFC_ADD (0)  Priority: 30000
Idle timeout: 0  Hard timeout: 0
Match: ETH_TYPE = IPv4 (0x0800), IPV4_SRC = 172.20.1.66
(sin instrucciones → acción = descartar)
```
**Decir:** «Este es el mensaje exacto con el que ONOS le ordenó al switch descartar al atacante. Tiene la misma cookie
que el flujo que vimos con `dump-flows`. No lleva instrucciones: en OpenFlow, un flujo sin acciones descarta el paquete.»

*(Opcional, en WS-2: `openflow_v4.type == 18 || openflow_v4.type == 19` muestra los `MULTIPART` de estadísticas
—FLOW, PORT_STATS, TABLE…— con los que ONOS lee los contadores. Salen unos 8 cada 10 s.)*

**Grafana:** en la fila «Detector SDN», la curva de 172.20.1.66 cruza el umbral de 80 y el panel de bloqueos se pone en 1.

---

## T8 · Después del bloqueo: el cable y la recuperación (WS-1 + VM-1 · 1:15)

**WS-1**, filtro:
```
tcp.flags.syn==1 && ip.addr==172.20.1.66
```
Desde las 14:29:46 solo aparecen `[SYN]` y `[TCP Retransmission] [SYN]` del atacante; **ningún SYN,ACK**:
```
10177  75.02  172.20.1.66 → 172.20.100.10  41164 → 80 [SYN]
10180  76.05  172.20.1.66 → 172.20.100.10  [TCP Retransmission] 41164 → 80 [SYN]
10244  78.02  172.20.1.66 → 172.20.100.10  36702 → 80 [SYN]
```
Conteo real por intervalos de 10 s (*Statistics → I/O Graph*, o tshark `-z io,stat`):

| Ventana | SYN de atk-N | SYN,ACK hacia atk-N |
|---|---|---|
| 0–10 s | 348 | 346 |
| 10–20 s | 56 | 58 |
| 20–30 s | 2 | 2 |
| 30–120 s (bloqueado) | 3–7 cada 10 s | **0** |

**Decir:** «El atacante sigue intentando, pero el switch de borde se traga sus paquetes. Lo que todavía llega
hacia él son los `408` y las retransmisiones de web-1, que cierra las conexiones viejas. La regla bloquea lo que
sale del atacante, no lo que va hacia él.»

**VM-1:**
```
en atk-N sh -c 'sed "s/\x1b\[[0-9;]*m//g" /root/ataques/ultimo.out' | grep -E "status on|^connected|service available" | tail -3
```
Evolución real, resumida:
```
0th second:   connected=0    service available: YES
15th second:  connected=400  service available: NO
45th second:  connected=257  closed=143
105th second: connected=54   closed=346   service available: NO
```
**Señalar:** desde el lado del atacante el servicio sigue «NO disponible», porque ya no le llega nada.

Para comprobar la recuperación, repetir hasta que salga 200:
```
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
en web-1 sh -c 'curl -s "http://localhost/server-status?auto" | grep -E "^(BusyWorkers|IdleWorkers)"'
```
```
HTTP 200 en 0.370511 s          ← 14:31:11, ~85 s después del bloqueo
BusyWorkers: 14
IdleWorkers: 136
```
**Decir:** «Sin que nadie interviniera: Apache liberó las conexiones del atacante por Timeout, en tandas, y el abonado
vuelve a ser atendido.»

---

## T9 · Dejar limpio (VM-1 + GUI · 0:20)

En la **consola del atacante**, `Ctrl+C`: imprime `detenido a los Xs` y para slowhttptest. Luego, en VM-1:
```
en atk-N pkill slowhttptest     # por si quedó algo suelto
nms "curl -s -u onos:rocks -X DELETE http://132.1.2.1:8181/onos/v1/acl/rules -w 'DELETE %{http_code}\n'"
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/acl/rules"
```
```
DELETE 204
{"aclRules":[]}
```
**GUI:** clic derecho en los dos enlaces → *Stop capture*.

---

## T10 · (Opcional) vid-N: video sobre el núcleo MPLS con RSVP-TE (2:00, +1:00 con S1)

**Decir:** «vid-N manda un video simulado de 1 Mbit/s por UDP, con iperf3, a srv-video, todo el tiempo. Entre PE-Norte
y PE-DC lo llevamos por un túnel RSVP-TE que reserva 1,5 Mbit/s y pasa por P1.»

Antes de empezar, en la GUI: *Start capture* en **PE-Norte ↔ P1**.

> ⚠️ **La etiqueta no es fija.** Cada vez que el túnel se vuelve a señalizar (un corte S1, un `reoptimize`, un reinicio)
> P1 asigna otra. Las salidas de abajo son del 2026-12-08 (**17**); desde la prueba de S1 del 2026-12-11 es **16**.
> Lee la que muestre `OutLabel` y di **esa** en P1 y en Wireshark.


**Consola de PE-Norte:**
```
enable
terminal length 0
show mpls traffic-eng tunnels brief | include VIDEO
show ip route 172.20.100.20
show mpls traffic-eng tunnels Tunnel0 | include State:|Explicit Route|OutLabel
show ip rsvp reservation
```
```
VIDEO PE-Norte -> PE-DC (srv...  10.255.255.3     -         Gi1/0     up/up
VIDEO PE-DC -> PE-Norte (vid...  10.255.255.1     Gi1/0     -         up/up
Routing entry for 172.20.100.20/32
  Known via "static", distance 1, metric 0 (connected)
  * directly connected, via Tunnel0
    State: explicit path option 1 is active
  OutLabel : GigabitEthernet1/0, 17
      Explicit Route: 10.0.12.2 10.0.23.1 10.0.23.2 10.255.255.3
To            From          Pro DPort Sport Next Hop      I/F      Fi Serv BPS
10.255.255.3  10.255.255.1  0   0     15    10.0.12.2     Gi1/0    SE LOAD 1500K
```
**Señalar:**
- la /32 del servidor de video sale por `Tunnel0`;
- el túnel usa la ruta explícita `VIA-P1` y sale por Gi1/0 con la **etiqueta que diga `OutLabel`** (hoy 16);
- la reserva es de 1500K.

**Consola de P1:**
```
enable
terminal length 0
show mpls forwarding-table
```
```
Local  Outgoing      Prefix            Bytes Label   Outgoing   Next Hop
17     Pop Label     10.255.255.1 0 [15]   \
                                       6838376892    Gi2/0      10.0.23.2
```
**Señalar:** P1 recibe esa misma etiqueta, hace *pop* y lo entrega hacia PE-DC. Por ahí han pasado ~6,8 GB de video.

```
en srv-video tail -3 /var/log/iperf3.log
```
```
[ 21] 2766.00-2767.00 sec   123 KBytes  1.01 Mbits/sec  2.584 ms  0/87 (0%)
[ 21] 2767.00-2768.00 sec   120 KBytes   985 Kbits/sec  2.249 ms  0/85 (0%)
```
**Señalar:** 1 Mbit/s recibido, jitter de ~2,5 ms y 0 % de pérdida.

**WS en PE-Norte ↔ P1** (pcap real de 40 s: 4232 tramas MPLS y 6 RSVP):
- filtro `mpls` → `MPLS Label: 17, Exp: 0, S: 1, TTL: 63`, y dentro `172.20.1.30 → 172.20.100.20 UDP 5201`
  (el video de vid-N; 1494 B por trama);
- filtro `rsvp` → refrescos cada ~30 s:
  ```
  10.0.12.2 → 10.0.12.1        RSVP RESV  SESSION: IPv4-LSP, Destination 10.255.255.3, Tunnel ID 0 ... LSP ID: 15
  10.255.255.1 → 10.255.255.3  RSVP PATH  SESSION: IPv4-LSP, Destination 10.255.255.3, Tunnel ID 0 ... LSP ID: 15
  ```

**Decir:** «En el cable no viaja IP «desnudo»: el video lleva la etiqueta que vimos en la tabla. RSVP refresca la
reserva con PATH de ida y RESV de vuelta.»

### S1 · (Opcional) Corte de un enlace bajo el túnel (+1:00)

**Consola de PE-Norte** (la misma de T10):
```
configure terminal
interface GigabitEthernet1/0
shutdown
end
show mpls traffic-eng tunnels Tunnel0 | include State:|Explicit Route|OutLabel
```
```
%LDP-5-NBRCHG: LDP Neighbor 10.255.255.2:0 (1) is DOWN (Interface not operational)
    State: dynamic path option 2 is active
  OutLabel : GigabitEthernet2/0, 23
      Explicit Route: 10.0.14.2 10.0.34.2 10.0.34.1 10.255.255.3
```
En VM-1:
```
en srv-video sh -c 'grep -E "\(([1-9][0-9]*(\.[0-9]+)?)%\)" /var/log/iperf3.log | tail -2'
nms "sudo tr -d '\000' < /var/log/snmptraps.log" | grep -a -A3 "1\.1\.5\.3$" | tail -4
```
```
[ 21] 2825.00-2826.00 sec  62.2 KBytes   510 Kbits/sec  3.790 ms  42/86 (49%)
iso.3.6.1.6.3.1.1.4.1.0 = OID: iso.3.6.1.6.3.1.1.5.3
iso.3.6.1.2.1.2.2.1.1.3 = INTEGER: 3
iso.3.6.1.2.1.2.2.1.2.3 = STRING: "GigabitEthernet1/0"
```
*(El grep de iperf3 muestra solo los segundos con pérdida distinta de 0 %. `1.1.5.3` es el OID del trap
`linkDown`.)*
**Señalar:**
- el túnel pasó solo a la opción dinámica por PE-Sur;
- el video perdió **un solo segundo a medias** (42 de 86 paquetes, unos 0,5 s);
- el NMS recibió el trap `linkDown` por SNMPv3.

**Restaurar (obligatorio).** Se espera unos 30 s a que la TE-DB vuelva a ver el enlace y se reoptimizan los
dos túneles. Si todavía dice `dynamic`, se repite la reoptimización a los 20 s.
**Consola de PE-Norte:**
```
configure terminal
interface GigabitEthernet1/0
no shutdown
end
mpls traffic-eng reoptimize Tunnel0
show mpls traffic-eng tunnels Tunnel0 | include State:
```
**Consola de PE-DC:**
```
enable
mpls traffic-eng reoptimize Tunnel1
show mpls traffic-eng tunnels Tunnel1 | include State:
```
→ `State: explicit path option 1 is active` en los dos túneles. Hoy Tunnel0 volvió a los ~90 s del `no shutdown`
y Tunnel1 necesitó una reoptimización más.

*(Nota: no usar `te.sh` ni `s1.sh` en vivo. Esos scripts matan el rol de video continuo de vid-N y no lo
vuelven a levantar.)*

---

## T11 · (Opcional) atk-L2: ataques de Capa 2 contra sw-Sur endurecido (2:00)

Antes de empezar, en la GUI: *Start capture* en **sw-Sur ↔ atk-L2**.

**Decir:** «La zona Sur no es SDN, así que la defiende el propio switch: DAI, port-security, BPDU Guard y la
separación de la VLAN de gestión.»

**A1 · ARP spoofing**, que dura 12 s:
En VM-1:
```
en atk-L2 ataque-l2 arp --segundos 12
en usu-S1 sh -c 'ping -c1 -W1 172.20.2.1 >/dev/null; ip neigh show 172.20.2.1'
```
**Consola de sw-Sur:**
```
enable
terminal length 0
show ip arp inspection statistics vlan 10
show logging | include SW_DAI
```
```
{"ataque": "arp", "tramas": 24, "atacante": "02:42:5e:3c:9f:00", "victima": ["172.20.2.11", ...], "gw": ["172.20.2.1", "ca:04:56:ae:00:08"]}
172.20.2.1 dev eth0 lladdr ca:04:56:ae:00:08 REACHABLE
 Vlan      Forwarded        Dropped     DHCP Drops      ACL Drops
   10             72             24              0             24
%SW_DAI-4-ACL_DENY: 2 Invalid ARPs (Res) on Gi0/3, vlan 10.([0242.5e3c.9f00/172.20.2.1/0242.9fc8.6c00/172.20.2.11/...])
```
**Señalar:**
- usu-S1 sigue viendo al gateway con su MAC real, `ca:04:56:ae:00:08`;
- DAI descartó **las 24 respuestas falsas** (24 *ACL Drops*);
- el log dice quién mintió: la MAC del atacante, `0242.5e3c.9f00`, diciendo ser 172.20.2.1.

**WS en sw-Sur ↔ atk-L2**, filtro:
```
arp.opcode==2 && eth.src==02:42:5e:3c:9f:00
```
```
7  3.545  02:42:5e:3c:9f:00 → 02:42:9f:c8:6c:00  ARP  172.20.2.1 is at 02:42:5e:3c:9f:00
8  3.545  02:42:5e:3c:9f:00 → ca:04:56:ae:00:08  ARP  172.20.2.11 is at 02:42:5e:3c:9f:00
```
**Decir:** «En el cable se ven las mentiras: "el gateway soy yo" a la víctima y "la víctima soy yo" al gateway. Salen
del atacante, pero el switch no las deja pasar.»

**A4 · MAC flooding** (1000 MAC aleatorias en 3 s):
En VM-1:
```
en atk-L2 ataque-l2 macflood --tramas 1000
```
**Consola de sw-Sur** (la misma de A1):
```
show port-security interface Gi0/3
show logging | include PORT_SECURITY
show interfaces status | include Gi0/3
```
```
Port Status                : Secure-up
Violation Mode             : Restrict
Maximum MAC Addresses      : 1
Security Violation Count   : 1000
%PORT_SECURITY-2-PSECURE_VIOLATION: Security violation occurred, caused by MAC address 0285.818f.2007 on port GigabitEthernet0/3.
Gi0/3     ACCESO atk-L2      connected    10         a-full   auto RJ45
```
**Señalar:**
- **1000 violaciones** y ninguna MAC nueva en la tabla, porque solo se permite una (la *sticky*);
- en modo *restrict* el puerto sigue arriba, no hace falta recuperarlo.

En Wireshark, el filtro `arp.src.proto_ipv4==172.20.2.200` muestra las 1000 tramas, cada una con una MAC de origen distinta.

**A0 · el hallazgo más grave: saltar a la red de gestión** (el atacante se pone una IP de la 132.1.2.0/24 e
intenta llegar a la API de ONOS):
```
en atk-L2 sh -c 'ip addr add 132.1.2.250/24 dev eth0; curl -s -m 6 -o /dev/null -w "API ONOS: HTTP %{http_code}\n" -u onos:rocks http://132.1.2.1:8181/onos/v1/devices; ping -c2 -W1 132.1.2.1 | tail -2; ip addr del 132.1.2.250/24 dev eth0'
```
```
API ONOS: HTTP 000
2 packets transmitted, 0 received, 100% packet loss, time 1023ms
```
En Wireshark, el filtro `arp.dst.proto_ipv4==132.1.2.1` muestra `Who has 132.1.2.1? Tell 132.1.2.250` repetido y **sin
respuesta**.

**Decir:** «Antes de endurecer el switch, desde este puerto se llegaba a la API de ONOS, y quien controla ONOS controla
toda la red SDN. Ahora el puerto está en la VLAN 10 de datos y la gestión va en la VLAN 99, así que ni siquiera
resuelve el ARP.» *(El comando quita la IP al final.)*

**Extra:** sw-Sur también le avisa al NMS. Cada mensaje DAI o PORT_SECURITY llega como trap SNMPv3, y DAI descartó
incluso los ARP del intento A0:
```
nms "sudo tr -d '\000' < /var/log/snmptraps.log" | grep -a -E "41\.1\.2\.3\.1\.5\." | cut -c1-140 | tail -3
```
```
iso.3.6.1.4.1.9.9.41.1.2.3.1.5.25 = STRING: "1 Invalid ARPs (Req) on Gi0/3, vlan 10.([0242.5e3c.9f00/132.1.2.250/0000.0000.0000/132.1.2.1/14
```

**Verificar** que la zona Sur sigue sana:
```
en usu-S1 curl -s -m 10 -o /dev/null -w "usu-S1 HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
en lento-S curl -s -m 20 -o /dev/null -w "lento-S HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
```
usu-S1 HTTP 200 en 0.066886 s
lento-S HTTP 200 en 0.719256 s
```
**No lanzar `ataque-l2 bpdu` en vivo.** BPDU Guard deja Gi0/3 en err-disabled y tarda unos 30 s en recuperarse; para
eso está la tabla A0–A4 del deck.

---

## Plan B · pcaps de respaldo (`expo/pcap/`)

Si la captura en vivo falla, se abre el pcap con doble clic y se usan los mismos filtros:

| Archivo | Enlace | Para qué bloque | Filtros |
|---|---|---|---|
| `slowloris_atk-N_acc-N.pcap` (2,7 MB) | acc-N ↔ atk-N | T6, T8 | `tcp.stream eq 5` + Follow · `tcp.flags.syn==1 && ip.addr==172.20.1.66` |
| `openflow_acc-N_gestion.pcap` (3,7 MB) | acc-N ↔ S-MGMT | T6, T7 | `openflow_v4.flowmod.priority == 30000` (frame 4882) · `openflow_v4.type == 14` |
| `vid_mpls_rsvp_PE-Norte-P1.pcap` (6,4 MB) | PE-Norte ↔ P1 | T10 | `mpls` · `rsvp` |
| `atkL2_arp_macflood_A0.pcap` (62 KB) | sw-Sur ↔ atk-L2 | T11 | `arp.opcode==2 && eth.src==02:42:5e:3c:9f:00` · `arp.dst.proto_ipv4==132.1.2.1` |

Los cuatro se capturaron el 2026-12-08 entre las 14:20 y las 14:33, durante las mismas pruebas de este documento.

**Si algo falla en vivo** (15 s y se pasa al plan B, sin depurar delante del profe):
- Wireshark no se abre → abrir el pcap de respaldo.
- Un Docker sin interfaces → Stop/Start del nodo.
- No aparece el bloqueo → `nms "systemctl is-active detector"`.
