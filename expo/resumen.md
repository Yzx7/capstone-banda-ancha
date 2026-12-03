# Resumen — Sustentación del Capstone (Redes de Banda Ancha, semana 16)

> **Única fuente de datos del deck.** Todo número de `presentacion.html` sale de aquí, y todo
> lo de aquí sale del informe final [`../informe_final/informe.md`](../informe_final/informe.md)
> (con `../PLAN.md` y los crudos de `../resultados/` como respaldo). Si un número no está en
> este archivo, no entra al deck.

## Qué evalúa el docente

- Daniel Díaz Ataucuri evalúa **informe + presentación + demostración en vivo**. El entorno
  tiene que levantar y correr en clase sin fallar.
- El sílabo fija el resultado de la Unidad IV: *red de banda ancha **auditada en Capa 2**,
  **monitoreada con SNMP/IDS**, con **core MPLS/RSVP-TE** y **gestionada centralizadamente
  mediante un controlador SDN***.
- Sin Capstone entregado y sustentado no se promedia la Unidad IV.
- Diferenciación frente al otro grupo (observabilidad, caudal por puerto con Grafana): **nuestro
  foco es la seguridad y la defensa automática**. Grafana es la evidencia, no el producto.

## Problema

- Punto de partida: el escenario SDN de la última tarea del curso (ONOS + 3 Open vSwitch en
  triángulo + 3 hosts). Reenvía cualquier tráfico y no tiene defensa alguna.
- **DoS lento (Slowloris):** el atacante abre cientos de conexiones HTTP y las mantiene vivas
  con una cabecera incompleta cada pocos segundos, hasta ocupar todos los procesos (*workers*)
  del servidor web.
- Apache, de fábrica, atiende como máximo **150** conexiones a la vez (`MaxRequestWorkers`);
  cada conexión ocupada se libera solo cuando vence el `Timeout`.
- Como casi no consume ancho de banda, **un monitoreo por volumen no lo distingue** de un
  cliente normal: en nuestras pruebas el ataque usó **33 kbit/s**, menos de la séptima parte
  del enlace de 256 kbit/s del usuario lento: 256 / 33 ≈ **7,8**.
- El escenario de partida solo cubría uno de los requisitos del sílabo (gestión por SDN).

## Estado del arte (las dos referencias base)

- Rahman et al. (2026), *"Low-and-Slow" DDoS detection using traffic flow analysis*:
  detectan el ataque por **características de flujo** (duración, tasa, tiempo entre paquetes),
  no por volumen. **Base del método.**
- Reed, Dooley y Kouadri Mostefaoui (2025), *Minimal overhead modelling of slow DoS attack
  detection…* (Future Internet): bastan **modelos livianos con pocos atributos**. Usan el
  mismo banco que nosotros (Apache 2.4 en Ubuntu Server 20.04, `MaxRequestWorkers` = 150) y
  advierten que **los clientes lentos legítimos son fuente de falsos positivos** → por eso E5
  y el usuario `lento-S`.
- Aporte del grupo: llevar esa firma por flujos **al controlador SDN** (las estadísticas de
  OpenFlow ya traen contadores por flujo) y **cerrar el lazo**: detectar *y* bloquear solo.

## Objetivos

- **General:** implementar una red de banda ancha híbrida MPLS + SDN, auditada y gestionada,
  que detecte y mitigue automáticamente ataques DoS lentos desde el controlador SDN, y medir
  su eficacia.
- Específicos: (1) núcleo MPLS con LDP y túneles RSVP-TE para el video; (2) ONOS controla las
  zonas SDN con un flujo OpenFlow por conexión TCP; (3) detector: firma *low-and-slow* +
  bloqueo con la app ACL, midiendo detección, recuperación y falsos positivos; (4) endurecer y
  auditar el switch L2 antes y después; (5) gestión SNMPv3 fuera de banda con Prometheus,
  Grafana y *traps*.

## Requisitos del sílabo y dónde se cumplen (Tabla 1 del informe)

| Requisito | Dónde se cumple | Resultado |
|---|---|---|
| Auditada en Capa 2 | Zona Sur: IOSvL2 endurecido + auditoría A0–A4 | 5/5 ataques frenados |
| Monitoreada con SNMP | SNMPv3 *authPriv* de los 4 routers y del sw-Sur → Prometheus/Grafana + *traps* | 5 equipos en `up` |
| Monitoreada con IDS | `detector.py`: IDS por flujos de OpenFlow | detección a los 30 s, 0 falsos positivos |
| Núcleo MPLS/RSVP-TE | Anillo de 4 C7200 con OSPF + LDP + túneles TE para el video | pérdida del video 48 % → 0 % |
| Gestión por controlador SDN | ONOS maneja los Open vSwitch del Norte y del centro de datos | bloqueo automático en el borde |

## Topología (cuatro dominios + gestión)

| Plano / zona | Red | Equipos |
|---|---|---|
| Gestión y control (fuera de banda) | 132.1.2.0/24 | ONOS (.1), NMS (.5), OVS (.11–.13), routers (.21–.24), sw-Sur (.25) |
| Zona Norte (SDN) | 172.20.1.0/24 | acc-N; usu-N1, usu-N2, vid-N, atk-N (.66) |
| Centro de datos (SDN) | 172.20.100.0/24 | dc-1, dc-2; web-1 (.10), web-2 (.11), srv-video, NMS (eth1) |
| Zona Sur (L2 legada) | 172.20.2.0/24 | sw-Sur (IOSvL2); usu-S1, lento-S, atk-L2 |
| Núcleo MPLS | 10.0.xy.0/30, Lo0 10.255.255.x | PE-Norte, P1, PE-DC, PE-Sur (C7200) |

- **OpenFlow y SNMP viajan fuera de banda** (switch S-MGMT): ni el ataque ni la congestión
  cortan ONOS ↔ switches ni NMS ↔ routers. ACL `PROTEGE-GESTION` en los bordes: los abonados no
  llegan a 132.1.2.0/24.
- Reutiliza trabajo del curso: anillo de la Tarea 04, escenario ONOS de la última tarea,
  ataques L2 de las Tareas 01 y 03.

## Implementación

- **22 nodos y 31 enlaces** en una GNS3 VM 2.2.58.1 con **8 vCPU y 18 GB** de RAM, sobre un
  servidor Proxmox, por VPN.
- Software: C7200 IOS 12.4(24)T5 (Dynamips) · IOSvL2 15.2 · Open vSwitch en Docker, OF 1.3 ·
  ONOS 2.7.0 (apps `openflow`, `fwd`, `acl`, `proxyarp`, `gui`) · hosts `capstone-host`
  (Ubuntu 20.04: Apache 2.4, `slowhttptest`, `iperf3`, Scapy, `tc netem`) · NMS Ubuntu 22.04
  (Prometheus, Grafana, `snmp_exporter`, `blackbox_exporter`, `snmptrapd`, `detector.py`).
- Todo por scripts (`build_project.py` por la API REST de GNS3) → **reproducible**. Por capas:
  0 base · 1 núcleo IP + SDN + defensa DoS (E1–E5) · 2 MPLS, RSVP-TE y SNMPv3 (T1, T2, S1) ·
  3 zona Sur auditada (A0–A4). Cada capa terminó verificada antes de la siguiente.
- ONOS: OVS con OpenFlow 1.3 y `fail-mode secure`; `fwd` con `matchIpv4Address`,
  `matchTcpUdpPorts` y `flowTimeout` = 60 s → **cada conexión TCP es un flujo propio** con sus
  contadores (por defecto `fwd` crea un flujo por par de MAC).

## Detector (`detector.py`, servicio en el NMS) — lazo con ONOS

1. Cada **T** s: `GET /onos/v1/flows`; separa las conexiones hacia el puerto 80 de sus flujos
   de vuelta.
2. Flujo **vivo**: sus bytes crecieron en los últimos `VIVO` = **25 s**.
3. Flujo **lento**: vivo, sigue enviando bytes con la conexión ya mayor de **D** s, a menos de
   `R` = **50 B/s**, y el servidor no le respondió más de **2000 bytes**.
4. Origen con **N o más** flujos lentos → `POST /onos/v1/acl/rules` (IP de origen, `DENY`) →
   ONOS instala el descarte **en el switch de borde del atacante** (acc-N).
5. Cada decisión → JSON + métrica en Prometheus. Desbloqueo con una sola llamada `DELETE`.

- La firma junta tres rasgos que un cliente normal no reúne a la vez: **muchas** conexiones
  desde un origen, **largas** y **casi vacías**. Un usuario lento tiene conexiones largas, pero
  pocas y con respuesta del servidor.
- Punto de operación final: **N = 80, D = 20 s, T = 5 s**.

## Resultados — defensa contra DoS lentos (E1–E5)

- Ataque: `slowhttptest -H -c 400 -r 50 -i 10` desde atk-N contra web-1: **400 conexiones**,
  50 por segundo, una cabecera cada **10 s**. Los abonados navegan contra web-1 y web-2 todo el
  tiempo y registran su tiempo de respuesta.

| Exp. | Escenario | Modo del detector |
|---|---|---|
| E1 | Línea base, solo tráfico legítimo | observar |
| E2 / E3 | Slowloris sin defensa; tiempo hasta la detección | observar |
| E4 | Slowloris con mitigación (Apache `Timeout` = 60 s) | bloquear |
| E4b | Igual que E4 con `Timeout` = 20 s y N = 80 | bloquear |
| E5 | Barrido de N, D y T sobre los flujos grabados en E2 | reproducción |

- **E1:** abonados del Norte ≈ **0,1 s**, lento-S **1,6 s**, sin fallos; ningún origen legítimo
  pasa de **3** conexiones lentas.
- **E2:** en menos de **20 s** los **150** *workers* de web-1 quedan ocupados; **todas las
  peticiones de los abonados caducan a los 10 s**; web-2 (no atacado) sigue respondiendo;
  ≈ **411** conexiones TCP establecidas en web-1 durante el ataque frente a **6** después;
  caudal del atacante **33 kbit/s** (256/33 ≈ 7,8).
- **E3:** detectado (172.20.1.66) a los **30 s** del inicio, con **332** conexiones lentas de
  **406** vivas. t_det ≈ D + Δcab = 20 s + 10 s = **30 s**; el sondeo (T = 5 s) agrega como
  máximo un ciclo, absorbido en la espera de la cabecera.
- **E4:** bloqueo a los **29,5 s**, descarte en acc-N, **ningún origen legítimo bloqueado**.
  El servicio no vuelve al instante: conexiones en web-1 por escalones de ≈ 150:
  **410 → 267 → 188 → 119 → 57 → 7**.
- **Recuperación:** t_rec ≈ ⌈conexiones del ataque / workers⌉ × `Timeout`.
  - E4 (`Timeout` 60 s): ⌈400/150⌉ × 60 = 3 × 60 = **180 s** (medido ≈ **200 s**).
  - E4b (`Timeout` 20 s): ⌈400/150⌉ × 20 = 3 × 20 = **60 s** (medido ≈ **92 s**).
  - Con `Timeout` 20 s la **mediana del tiempo de respuesta durante la fase de ataque baja de
    10 s a 0,11 s**. 20 s sigue siendo mayor que los 10 s entre cabeceras: no frena el ataque
    solo, acorta la cola que queda tras el bloqueo.
- **E5:** el detector grabó los **91** ciclos de flujos de E2; se repasaron por la misma
  función de decisión con **45** combinaciones de N, D y T. Extracto:

| N | D (s) | T (s) | Detección (s) | Máx. legítimo | Falsos positivos |
|---|---|---|---|---|---|
| 40 | 10 | 5 | 30,0 | 49 | NMS |
| 40 | 20 | 5 | 30,0 | 34 | — |
| 40 | 20 | 30 | 30,0 | 103 | NMS |
| 40 | 40 | 5 | 45,1 | 21 | — |
| **80** | **20** | **5** | **30,0** | **34** | **—** |
| 80 | 20 | 30 | 30,0 | 103 | NMS |
| 80 | 40 | 5 | 45,1 | 21 | — |

  - Bajo ataque los legítimos **también parecen lentos** (cierres reintentados): la sonda del
    NMS llegó a **34**, cerca del umbral inicial N = 40.
  - **N = 80, D = 20 s, T = 5 s**: detecta en 30 s, sin falsos positivos; margen = N / máx.
    legítimo = 80 / 34 ≈ **2,3**; el atacante supera las **330** conexiones lentas.
  - Con **T = 30 s** el máx. legítimo sube a **103** (el sondeo queda más espaciado que `VIVO`).
    Regla: `VIVO` ≥ T + intervalo de cabeceras.
  - El **usuario lento nunca pasó de 7** conexiones lentas.

| Indicador | Sin defensa (E2) | Con detector (E4b) |
|---|---|---|
| Tiempo de respuesta de los abonados durante el ataque (mediana) | 10 s (*timeout*) | 0,11 s |
| Tiempo hasta detectar / bloquear | 30 s (solo observa) | 29,5 s |
| Caudal del atacante | 33 kbit/s | bloqueado en acc-N |
| Falsos positivos (usuario lento, abonados, NMS) | — | 0 |
| Servicio normal tras el bloqueo | — | ≈ 92 s (`Timeout` 20 s) |

## Resultados — ingeniería de tráfico y gestión del núcleo (T1, T2, S1)

- Conflicto forzado: costos OSPF → el IGP va de PE-Norte a PE-DC **por PE-Sur**
  (5 + 5 = **10**) y no por P1 (10 + 10 = **20**); el tramo PE-Sur ↔ PE-DC se limita a
  **2 Mbit/s** (`shape average 2000000`).
- Video (vid-N → srv-video, **1 Mbit/s**) por `Tunnel0`/`Tunnel1`: **ruta explícita por P1**,
  **1,5 Mbit/s reservados con RSVP**, opción dinámica de respaldo; solo el video entra (ruta
  estática /32, sin `autoroute`).
- El emulador no es el cuello: por P1 pasan **4 Mbit/s** sin pérdida; el tramo estrecho entrega
  **1,96 Mbit/s**.
- Cada corrida: video primero y a los 3 s usu-N2 envía **3 Mbit/s UDP** a web-2 (también por el
  tramo estrecho). Tres corridas de cada uno:

| | T1 (sin TE) | T2 (con TE) |
|---|---|---|
| Camino del video | PE-Sur (tramo de 2 Mbit/s) | P1 (`Tunnel0`, 1,5 Mbit/s RSVP) |
| Pérdida del video | 50,1 % · 49,0 % · 45,3 % (media **48,1 %**) | **0 % · 0 % · 0 %** |
| *Jitter* del video | 2,8–3,8 ms | 2,4–4,0 ms |
| Carga recibida por web-2 (de 3 Mbit/s) | 1,45–1,50 Mbit/s | 1,87–1,89 Mbit/s |

- Media T1 = (50,1 + 49,0 + 45,3) / 3 = 144,4 / 3 ≈ **48,1 %**.
- En T2 la carga también mejora (≈ 1,5 → ≈ 1,9 Mbit/s): la TE protege al video **y** usa mejor
  la capacidad.
- **S1:** con el video en curso se apaga Gi1/0 de PE-Norte (primer salto de `Tunnel0`) →
  *trap* SNMPv3 **linkDown** cifrado al NMS; el túnel pasa a la opción dinámica por PE-Sur; el
  video pierde **44 de 5180 paquetes (0,85 %)**, todos en el mismo segundo → corte de
  **≈ 0,5 s**. Al restaurar, `mpls traffic-eng reoptimize` lo devuelve por P1.
- Gestión: 4 routers + sw-Sur solo por su interfaz de gestión, **SNMPv3 authPriv (SHA +
  AES-128)**, ACL que solo deja al NMS, *engineID* fijo (para descifrar *traps*). Una clave
  errónea falla en la autenticación. **5 equipos en `up`** en Prometheus; fila «Núcleo» en
  Grafana.

## Resultados — auditoría de la zona L2 (A0–A4)

- Método: atacar el sw-Sur **de fábrica** (línea base) → aplicar controles → **repetir los
  mismos ataques**. Un script los lanza desde atk-L2 con Scapy, toma evidencia del switch, de
  la víctima y del gateway y arma la tabla *control → evidencia → resultado*. Antes se verifica
  que usu-S1 navega a web-1 cruzando el núcleo (HTTP 200).

| # | Ataque | Control | Línea base | Endurecido |
|---|---|---|---|---|
| A0 | Salto al plano de gestión (IP 132.1.2.x → API de ONOS) | VLAN 10 (datos) ≠ VLAN 99 (gestión) | HTTP 200: controlador expuesto | HTTP 000 |
| A1 | ARP *spoofing* entre usu-S1 y el gateway | DAI + ACL ARP estática | víctima y gateway envenenados | 20/20 respuestas falsas descartadas |
| A2 | BPDU de prioridad 0 (raíz falsa) | BPDU Guard + PortFast; Root Guard en el uplink | el atacante pasa a ser la raíz | puerto en *err-disable*, *trap* al NMS, vuelve solo a los 30 s |
| A3 | Inyección LLDP (vecino «CORE-FALSO») | LLDP solo en el uplink | el vecino falso aparece | sin vecino falso |
| A4 | *MAC flooding* (3000 MAC aleatorias) | *port-security* (1 MAC *sticky*, *restrict*) | tabla MAC de 14 a 3014 entradas | tabla sin cambios, 3000 violaciones |

- **5/5 vulnerables de fábrica → 5/5 frenados.** Repetido tras reiniciar el switch: mismo
  resultado (los controles persisten).
- **Hallazgo A0 (no estaba en el plan):** de fábrica todos los puertos del sw-Sur estaban en la
  **VLAN 1**, incluido el que va al switch de gestión → LAN de abonados del Sur y plano de
  gestión = un solo dominio de difusión. Con una IP 132.1.2.x el atacante llegaba **por Capa 2**
  a la API de ONOS, sin pasar por ningún router ni por la ACL `PROTEGE-GESTION`: **entrega el
  controlador de toda la red SDN**. Separar la gestión en su VLAN lo cerró.
- Controles ajustados para no dejar sin servicio al abonado: en A4 *restrict* descarta y cuenta
  pero no apaga el puerto; en A2 el puerto se apaga, el NMS recibe el *trap* y se recupera solo
  a los 30 s.

## Discusión y límites

- ¿Bastan las estadísticas de flujo de OpenFlow? **Sí, si `fwd` crea un flujo por conexión.**
  Atacante > 330 conexiones lentas; legítimos ≤ 34; usuario lento ≤ 7. Sin capturar paquetes ni
  instalar agentes en los hosts.
- Ciclo: detección y bloqueo ≈ 30 s (fijados por D y el intervalo de cabeceras). Recuperación
  la fija el servidor. **La red corta el ataque, pero no puede vaciar las colas de Apache.**
- Sondeo: entre 5 y 10 s no cambia la detección; a 30 s el detector se vuelve impreciso.
- **Red y servidor se complementan:** el bloqueo en el controlador protege a todos los
  servidores y detiene el ataque en el borde, antes del núcleo; bajar el `Timeout` acorta la
  recuperación de ≈ 200 s a ≈ 92 s.
- Límites: detector por IP de origen (un ataque distribuido bajo N no lo activa); umbrales
  calibrados con un solo perfil (`slowhttptest -H`; *Slow POST* / *Slow Read* tienen otra
  firma); IOSvL2 sin `storm-control` ni *traps* de *port-security* (llegan como *traps* de
  syslog); red emulada (tiempos de Dynamips ≠ equipo físico; el tramo estrecho sí se verificó
  con 1,96 Mbit/s).

## Conclusiones (6 del informe)

1. Red híbrida implementada y verificada que cumple los requisitos del sílabo.
2. Un Slowloris de 33 kbit/s basta para tumbar un Apache de fábrica; el monitoreo por caudal no
   lo ve. **Hay que mirar las conexiones, no el volumen.**
3. Las estadísticas de flujo de OpenFlow por la API de ONOS bastan: bloqueo en el borde a los
   29,5 s, sin falsos positivos, N = 80 / D = 20 s / T = 5 s, margen 2,3.
4. La recuperación depende del servidor: ⌈conexiones/workers⌉ × `Timeout`; con 20 s la mediana
   baja de 10 s a 0,11 s. Defensa en el controlador + ajuste del servidor se complementan.
5. RSVP-TE protege al video (48,1 % → 0 %); ante una falla, corte ≈ 0,5 s notificado por *trap*
   SNMPv3 cifrado.
6. Un switch L2 de fábrica es vulnerable a los 5 ataques; el peor, el salto a gestión que
   exponía el controlador SDN. Con los controles, 5/5 frenados.

## Trabajo futuro

- Detector contra ataques distribuidos (agregar por servidor de destino además de por origen).
- IDS clásico (Suricata) con espejo de puerto en el DC, comparado con el detector por flujos.
- Probar la defensa durante una falla del núcleo (bloqueo estable mientras los túneles se
  reencaminan).
- Evaluar `mod_reqtimeout` y las variantes *Slow POST* y *Slow Read*.

## Demo en vivo (qué se mostrará)

Red normal (web-1 responde en ≈ 0,1 s) → ataque Slowloris desde atk-N → Grafana: *workers* de
web-1 al tope y tiempo de respuesta de los abonados en 10 s → el detector bloquea solo a
≈ 30 s (regla `DENY` en ONOS) → recuperación por escalones (≈ 92 s con `Timeout` 20 s) →
servicio normal. Plan B: evidencias de E4/E4b (figuras 41 y 45) y video grabado.
