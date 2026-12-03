---
lang: es-PE
---

# Resumen

Este proyecto implementa, en GNS3, una red de banda ancha **híbrida** como la de un operador: un núcleo **MPLS con ingeniería de tráfico RSVP-TE**, una zona de acceso y un centro de datos **SDN** controlados por ONOS, una zona **L2 legada** con un switch Cisco endurecido y un plano de **gestión fuera de banda** con SNMPv3, Prometheus y Grafana. Sobre esa red se desarrolló el aporte central del grupo: un **detector de ataques de denegación de servicio lentos** (*slow DoS*, tipo Slowloris) que lee las estadísticas de flujo de OpenFlow a través de la API de ONOS y, cuando reconoce la firma del ataque, ordena al controlador bloquear al atacante en su switch de borde.

Los resultados se midieron con experimentos repetibles. Un Slowloris de solo **33 kbit/s** dejó sin servicio al servidor web (todas las peticiones de los abonados caducaron a los 10 s). El detector bloqueó al atacante a los **29,5 s** del inicio del ataque, **sin falsos positivos** sobre los clientes legítimos, incluido un cliente con enlace lento. Con el servidor ajustado, la mediana del tiempo de respuesta durante el ataque bajó de 10 s a **0,11 s**. En el núcleo, el túnel RSVP-TE redujo la pérdida del video bajo congestión de **48,1 % a 0 %**, y ante la caída de un enlace el túnel se reencaminó con un corte de unos 0,5 s, notificado al NMS por un *trap* SNMPv3. En la zona L2, los cinco ataques de la auditoría (salto al plano de gestión, ARP *spoofing*, BPDU falsos, inyección LLDP y *MAC flooding*) tuvieron efecto contra la configuración de fábrica y **los cinco quedaron frenados** tras el endurecimiento.

# Introducción

## Problema

El punto de partida fue el escenario SDN de la última tarea del curso [@diaz2025sdn]: un controlador ONOS con tres Open vSwitch en triángulo y tres hosts. Ese escenario reenvía cualquier tráfico y no tiene defensa alguna. En particular, no resiste un **ataque DoS lento**: el atacante abre cientos de conexiones HTTP y las mantiene vivas enviando una cabecera incompleta cada pocos segundos, hasta ocupar todos los procesos del servidor web [@reed2025]. Como el ataque casi no consume ancho de banda, un monitoreo por volumen de tráfico no lo distingue de un cliente normal [@rahman2026].

Además, el sílabo pide para el proyecto integrador de la Unidad IV una red **auditada en Capa 2**, **monitoreada con SNMP/IDS**, con **núcleo MPLS/RSVP-TE** y **gestionada por un controlador SDN**. El escenario de partida solo cubría el último punto.

## Objetivos

**Objetivo general.** Implementar una red de banda ancha híbrida MPLS + SDN, auditada y gestionada, que detecte y mitigue automáticamente ataques DoS lentos desde el controlador SDN, y medir su eficacia.

**Objetivos específicos.**

1. Construir en GNS3 un núcleo MPLS con LDP y túneles RSVP-TE que garanticen el ancho de banda del video ante la congestión.
2. Controlar con ONOS las zonas SDN (acceso Norte y centro de datos) con un flujo OpenFlow por conexión TCP.
3. Desarrollar un detector que lea los flujos de ONOS, reconozca la firma *low-and-slow* y bloquee al atacante con la aplicación ACL, y medir su tiempo de detección, su tiempo de recuperación y sus falsos positivos.
4. Endurecer el switch de la zona L2 y auditarlo con ataques reales antes y después de aplicar los controles.
5. Gestionar todos los equipos por SNMPv3 desde un NMS fuera de banda, con métricas en Prometheus y Grafana y *traps* de los eventos de red.

La Tabla 1 relaciona cada requisito del sílabo con la parte de la red que lo cumple.

: Tabla 1. Requisitos del sílabo y dónde se cumplen.

| Requisito | Dónde se cumple | Resultado |
|---|---|---|
| Auditada en Capa 2 | Zona Sur: IOSvL2 endurecido + auditoría A0–A4 | 5/5 ataques frenados |
| Monitoreada con SNMP | SNMPv3 *authPriv* de los 4 routers y del sw-Sur → Prometheus/Grafana + *traps* | 5 equipos en `up` |
| Monitoreada con IDS | `detector.py`: IDS por flujos de OpenFlow | detección a los 30 s, 0 falsos positivos |
| Núcleo MPLS/RSVP-TE | Anillo de 4 routers C7200 con OSPF + LDP + túneles TE para el video | pérdida del video 48 % → 0 % |
| Gestión por controlador SDN | ONOS maneja los Open vSwitch del Norte y del centro de datos | bloqueo automático en el borde |

# Marco teórico

**SDN y OpenFlow.** SDN separa el plano de control del de datos: el controlador mantiene una vista global y la expone a las aplicaciones por una interfaz *northbound* [@rfc7426]. ONOS implementa esa interfaz como una API REST [@berde2014; @onosrest]. En OpenFlow 1.3 cada entrada de flujo tiene contadores propios de paquetes, bytes y duración, y una entrada sin acciones descarta los paquetes que coinciden con ella [@of13; @pfaff2015].

**DoS lento.** Slowloris envía peticiones HTTP cuyas cabeceras nunca terminan. Apache dedica un proceso (*worker*) a cada conexión y, con su configuración de fábrica, atiende como máximo 150 a la vez (`MaxRequestWorkers`). Cada conexión ocupada se libera solo cuando vence el `Timeout` del servidor [@apachecore]. Los estudios recientes detectan este ataque por **características de flujo** (duración, tasa, tiempo entre paquetes) y no por volumen [@rahman2026], y muestran que bastan modelos livianos con pocos atributos [@reed2025].

**MPLS y RSVP-TE.** MPLS reenvía por etiquetas que LDP distribuye siguiendo las rutas del IGP [@rfc3031; @rfc5036]. RSVP-TE crea túneles con una ruta explícita y un ancho de banda reservado en cada salto, de modo que un tráfico elegido no siga el camino del IGP [@rfc3209; @ciscompls].

**SNMPv3.** El modelo de seguridad basado en usuarios (USM) agrega autenticación y cifrado a SNMP (*authPriv*) [@rfc3414]. El NMS consulta los contadores de interfaz y recibe *traps* cifrados de los eventos.

**Seguridad en Capa 2.** Un switch con su configuración de fábrica confía en todo lo que recibe: respuestas ARP, BPDU de STP, anuncios LLDP y direcciones MAC de origen. Los controles clásicos son *Dynamic ARP Inspection*, BPDU Guard y Root Guard, LLDP solo en los enlaces de infraestructura y *port-security* [@ciscol2sec; @ieee8021d; @ieee8021ab].

# Diseño de la red

## Topología

La red tiene cuatro dominios unidos por el núcleo MPLS (Figura 1). Cada dominio cumple un rol y reutiliza trabajo de tareas anteriores del curso: el anillo de la Tarea 04, el escenario ONOS de la última tarea y los ataques L2 de las Tareas 01 y 03.

![Figura 1. Topología final: núcleo MPLS + RSVP-TE, zonas SDN (Norte y centro de datos), zona Sur L2 legada y plano de gestión fuera de banda.](../figuras/topologia_final.png){width=100%}

: Tabla 2. Planos y direccionamiento.

| Plano / zona | Red | Equipos |
|---|---|---|
| Gestión y control (fuera de banda) | 132.1.2.0/24 | ONOS (.1), NMS (.5), OVS (.11–.13), routers (.21–.24), sw-Sur (.25) |
| Zona Norte (SDN) | 172.20.1.0/24 | acc-N; usu-N1, usu-N2, vid-N, atk-N |
| Centro de datos (SDN) | 172.20.100.0/24 | dc-1, dc-2; web-1, web-2, srv-video, NMS (eth1) |
| Zona Sur (L2 legada) | 172.20.2.0/24 | sw-Sur (IOSvL2); usu-S1, lento-S, atk-L2 |
| Núcleo MPLS | 10.0.xy.0/30, Lo0 10.255.255.x | PE-Norte, P1, PE-DC, PE-Sur (C7200) |

**El canal OpenFlow y el SNMP viajan fuera de banda**, por el switch de gestión S-MGMT. Así, ni el ataque ni la congestión del plano de datos pueden cortar la comunicación entre ONOS y los switches, ni entre el NMS y los routers. Además, una ACL en los routers de borde (`PROTEGE-GESTION`) impide que los abonados lleguen a la red 132.1.2.0/24.

## Núcleo MPLS con ingeniería de tráfico

El anillo corre OSPF en el área 0 y MPLS con LDP en sus cuatro enlaces. Para que la ingeniería de tráfico tenga sentido se fuerza un conflicto (Tabla 3): los costos OSPF hacen que el IGP vaya de PE-Norte a PE-DC **por PE-Sur**, y el tramo PE-Sur ↔ PE-DC se limita a **2 Mbit/s** con *shaping*. El camino por P1 queda libre.

: Tabla 3. Costos y capacidades del anillo.

| Enlace | Costo OSPF | Capacidad |
|---|---|---|
| PE-Norte ↔ P1 · P1 ↔ PE-DC | 10 | 1 Gbit/s |
| PE-Norte ↔ PE-Sur | 5 | 1 Gbit/s |
| PE-Sur ↔ PE-DC | 5 | 2 Mbit/s (`shape average 2000000`) |

El costo de cada camino es la suma de sus enlaces:

- vía PE-Sur: 5 + 5 = **10**;
- vía P1: 10 + 10 = **20**.

Por eso el IGP elige PE-Sur. El video (vid-N → srv-video, 1 Mbit/s) se envía por los túneles `Tunnel0` y `Tunnel1`, con **ruta explícita por P1** y **1,5 Mbit/s reservados con RSVP**, más una opción dinámica de respaldo. Solo el video entra al túnel, por una ruta estática /32, sin `autoroute`.

## Dominio SDN

Los tres Open vSwitch (acc-N, dc-1 y dc-2) se conectan a ONOS 2.7.0 con OpenFlow 1.3 y `fail-mode secure`. La aplicación de reenvío reactivo `fwd` se configuró con `matchIpv4Address`, `matchTcpUdpPorts` y `flowTimeout` = 60 s. Con eso **cada conexión TCP es un flujo propio** con sus contadores, que es lo que necesita el detector. Por defecto, `fwd` crea un flujo por par de direcciones MAC y las conexiones no se distinguen.

## Zona Sur L2

La zona Sur representa la parte del operador que todavía no migró a SDN: un switch IOSvL2 (sw-Sur) con tres abonados. Uno de ellos es un **usuario legítimo lento** (lento-S, con `tc netem` de 300 ms y 256 kbit/s), que sirve para comprobar que el detector no lo confunde con un atacante. Otro es el atacante L2 (atk-L2).

## Detector de DoS lentos

El detector (`detector.py`) corre como servicio en el NMS y cierra un lazo de control con ONOS:

1. Cada `T` segundos pide los flujos a ONOS (`GET /onos/v1/flows`) y separa las conexiones hacia el puerto 80 de sus flujos de vuelta.
2. Un flujo está **vivo** si sus bytes crecieron en los últimos `VIVO` = 25 s.
3. Un flujo es **lento** si, estando vivo, sigue enviando bytes con la conexión ya mayor de `D` segundos, a menos de `R` = 50 B/s y sin que el servidor le haya respondido más de 2000 bytes.
4. Un origen con **`N` o más flujos lentos** se bloquea: el detector envía `POST /onos/v1/acl/rules` con la IP del origen y la acción `DENY`, y ONOS instala la regla de descarte en el switch de borde del atacante.
5. Cada decisión queda registrada en un archivo JSON y como métrica en Prometheus. El bloqueo se retira con una sola llamada `DELETE`.

La firma combina tres rasgos que un cliente normal no reúne a la vez: muchas conexiones desde un mismo origen, largas y casi vacías. Un usuario lento tiene conexiones largas, pero pocas y con respuesta del servidor.

# Implementación

La red completa (22 nodos y 31 enlaces) corre en una GNS3 VM 2.2.58.1 con 8 vCPU y 18 GB de RAM, sobre un servidor Proxmox al que se accede por VPN. La Tabla 4 resume las imágenes usadas.

: Tabla 4. Software de los nodos.

| Nodo | Imagen / software |
|---|---|
| Routers del núcleo | Cisco C7200, IOS 12.4(24)T5 *adventerprisek9* (Dynamips) |
| sw-Sur | Cisco IOSvL2 15.2 (QEMU/KVM) |
| Switches SDN | Open vSwitch en Docker, OpenFlow 1.3 |
| Controlador | ONOS 2.7.0 en Docker (apps `openflow`, `fwd`, `acl`, `proxyarp`, `gui`) |
| Hosts | Imagen propia `capstone-host` (Ubuntu 20.04): Apache 2.4, `slowhttptest`, `iperf3`, Scapy, `tc netem` |
| NMS | Ubuntu Server 22.04: Prometheus, Grafana, `snmp_exporter`, `blackbox_exporter`, `snmptrapd`, `detector.py` |

Todo el proyecto se construye por scripts, de modo que es reproducible: `build_project.py` crea los nodos y enlaces por la API REST de GNS3, escribe la configuración de arranque de los routers y aplica cada capa (`sdn`, `capa2`, `capa3`). Se trabajó por capas, y cada una terminó funcionando y verificada antes de pasar a la siguiente:

- **Capa 0:** base del entorno (puente de gestión con NAT, imágenes y plantillas).
- **Capa 1:** núcleo IP, dominio SDN y defensa contra DoS lentos (experimentos E1–E5).
- **Capa 2:** MPLS, RSVP-TE y SNMPv3 (experimentos T1, T2 y S1).
- **Capa 3:** zona Sur endurecida y auditada (ataques A0–A4).

La guía de laboratorio que acompaña este informe documenta paso a paso la instalación y la configuración de cada capa, con las capturas tomadas al ejecutarla. La Figura 2 muestra el proyecto terminado en GNS3.

![Figura 2. Proyecto `Capstone-Hibrida` en GNS3 al cerrar la Capa 3, con los costos OSPF, los túneles RSVP-TE, el tramo de 2 Mbit/s y los controles del sw-Sur.](../informe_instalacion/capturas_doc/40.1_gns3_topologia_capstone_hibrida.png){width=100%}

![Figura 3. Vista de topología de ONOS: los tres Open vSwitch del dominio SDN y los hosts descubiertos.](../informe_instalacion/capturas_doc/43_onos_gui_topologia_capa1.png){width=80%}

# Resultados

## Defensa contra DoS lentos (E1–E5)

Cada experimento lo orquesta un script que deja el detector en el modo pedido, marca el instante de cada fase y, al final, consulta Prometheus en esas ventanas. Los abonados navegan contra web-1 y web-2 durante todo el experimento y registran su tiempo de respuesta. El ataque es `slowhttptest -H -c 400 -r 50 -i 10` desde atk-N contra web-1 [@slowhttptest]: 400 conexiones, abiertas a 50 por segundo, con una cabecera cada 10 s.

: Tabla 5. Experimentos de la defensa contra DoS lentos.

| Exp. | Escenario | Modo del detector |
|---|---|---|
| E1 | Línea base, solo tráfico legítimo | observar |
| E2 / E3 | Slowloris sin defensa; tiempo hasta la detección | observar |
| E4 | Slowloris con mitigación (Apache `Timeout` = 60 s) | bloquear |
| E4b | Igual que E4 con `Timeout` = 20 s y N = 80 | bloquear |
| E5 | Barrido de N, D y T sobre los flujos grabados en E2 | reproducción |

**E1, línea base.** Sin ataque, los abonados del Norte reciben la página en unos 0,1 s y lento-S en 1,6 s, sin fallos. Ningún origen legítimo pasa de 3 conexiones lentas.

**E2, impacto sin defensa.** En menos de 20 s los 150 *workers* de web-1 quedaron ocupados y **las peticiones de todos los abonados caducaron a los 10 s**. web-2, que no era atacado, siguió respondiendo. En web-1 había unas 411 conexiones TCP establecidas durante el ataque, frente a 6 después. El caudal del atacante, medido con los contadores de sus flujos, fue de **33 kbit/s**. Es menos de la séptima parte del enlace de 256 kbit/s del usuario lento:

$$\frac{256\ \text{kbit/s}}{33\ \text{kbit/s}} \approx 7{,}8$$

Un monitoreo por caudal de interfaz no podría separar al atacante de un abonado común. Por eso el detector mira el **número y la forma de las conexiones**, no el volumen.

**E3, tiempo de detección.** En modo observar, el detector identificó al atacante (172.20.1.66) **30 s** después del inicio del ataque, con 332 conexiones lentas de 406 vivas. Ese tiempo sale casi entero de la propia firma: una conexión solo cuenta como lenta cuando supera la edad mínima D y vuelve a enviar su siguiente cabecera:

$$t_{\text{det}} \approx D + \Delta_{\text{cab}} = 20\ \text{s} + 10\ \text{s} = 30\ \text{s}$$

El intervalo de sondeo (T = 5 s) agrega como máximo un ciclo, que queda absorbido en la espera de la cabecera.

![Figura 4. Señal del detector en E2: el atacante pasa de 0 a 400 conexiones lentas, mientras el máximo entre los orígenes legítimos no pasa de 34.](../informe_instalacion/capturas_raw/42_grafica_detector_e2.png){width=85%}

**E4 y E4b, mitigación y recuperación.** En modo bloquear, el detector cortó el ataque a los **29,5 s**: ONOS instaló el descarte en acc-N y **ningún origen legítimo fue bloqueado** (Figura 5). Pero el servicio no se recuperó al instante. Las conexiones abiertas en web-1 bajaron por escalones de unas 150 (410 → 267 → 188 → 119 → 57 → 7).

![Figura 5. E4: evento de bloqueo a los 29,5 s y conexiones TCP en web-1 cada 15 s.](../informe_instalacion/capturas_doc/32_e4_ataque_con_bloqueo.png){width=90%}

La explicación está en el servidor. Las conexiones que no caben en los 150 *workers* esperan en la cola del sistema operativo. Tras el bloqueo, el atacante ya no envía nada, pero Apache no lo sabe: cada tanda de 150 conexiones tarda un `Timeout` en caducar y solo entonces se acepta la siguiente. El tiempo de recuperación se estima así:

$$t_{\text{rec}} \approx \left\lceil \frac{\text{conexiones del ataque}}{\text{workers}} \right\rceil \times \text{Timeout}$$

- E4 (`Timeout` = 60 s): ⌈400 / 150⌉ × 60 s = 3 × 60 s = **180 s** (medido: unos 200 s tras el bloqueo).
- E4b (`Timeout` = 20 s): ⌈400 / 150⌉ × 20 s = 3 × 20 s = **60 s** (medido: unos 92 s tras el bloqueo).

Con `Timeout` = 20 s, la **mediana del tiempo de respuesta durante la fase de ataque bajó de 10 s a 0,11 s** (Figura 6). Ese valor sigue siendo mayor que los 10 s entre cabeceras del ataque, así que no lo frena por sí solo. Lo que hace es acortar la cola que queda después del bloqueo.

![Figura 6. Arriba: peor tiempo de respuesta entre los abonados. Abajo: conexiones TCP abiertas en web-1. Franja gris: ataque en curso; línea discontinua: bloqueo.](../informe_instalacion/capturas_raw/41_grafica_impacto_e2_e4_e4b.png){width=100%}

**E5, umbrales y falsos positivos.** Repetir el ataque para cada combinación de parámetros habría tomado horas. En su lugar, el detector grabó cada ciclo de flujos de E2, y un script volvió a pasar esos 91 ciclos por la misma función de decisión del servicio, con 45 combinaciones de N, D y T. La Tabla 6 muestra un extracto.

: Tabla 6. Extracto del barrido de E5 (detección del atacante, máximo de conexiones lentas de un origen legítimo y falsos positivos).

| N | D (s) | T (s) | Detección (s) | Máx. legítimo | Falsos positivos |
|---|---|---|---|---|---|
| 40 | 10 | 5 | 30,0 | 49 | NMS |
| 40 | 20 | 5 | 30,0 | 34 | — |
| 40 | 20 | 30 | 30,0 | 103 | NMS |
| 40 | 40 | 5 | 45,1 | 21 | — |
| **80** | **20** | **5** | **30,0** | **34** | **—** |
| 80 | 20 | 30 | 30,0 | 103 | NMS |
| 80 | 40 | 5 | 45,1 | 21 | — |

Del barrido salen cuatro conclusiones:

- **Bajo ataque, los clientes legítimos también parecen lentos.** Sus peticiones abortadas reintentan el cierre de la conexión más allá de los 20 s. La sonda del NMS llegó a 34 conexiones lentas, cerca del umbral inicial N = 40.
- **El punto de operación elegido es N = 80, D = 20 s y T = 5 s.** Detecta igual de rápido (30 s), sin falsos positivos, y deja un margen holgado sobre el peor caso legítimo, mientras que el atacante supera las 330 conexiones lentas:

$$\text{margen} = \frac{N}{\text{máx. legítimo}} = \frac{80}{34} \approx 2{,}3$$

- **Un sondeo demasiado espaciado degrada al detector.** Con T = 30 s el máximo legítimo sube a 103: la lectura queda más espaciada que la ventana `VIVO` = 25 s y las conexiones activas parecen cerradas entre dos lecturas. La regla de diseño es `VIVO` ≥ T + intervalo de cabeceras.
- **El usuario lento nunca pasó de 7 conexiones lentas** en ningún experimento: tiene pocas conexiones largas y además recibe datos del servidor.

La Figura 7 muestra el tablero de Grafana con la fila del detector y del servicio durante un ataque.

![Figura 7. Grafana: fila del detector (conexiones lentas por origen y bloqueos) y del servicio (workers de Apache y tiempo de respuesta).](../informe_instalacion/capturas_doc/45_grafana_fila_detector.png){width=100%}

: Tabla 7. Resumen de la defensa contra DoS lentos.

| Indicador | Sin defensa (E2) | Con detector (E4b) |
|---|---|---|
| Tiempo de respuesta de los abonados durante el ataque (mediana) | 10 s (*timeout*) | 0,11 s |
| Tiempo hasta detectar / bloquear | 30 s (solo observa) | 29,5 s |
| Caudal del atacante | 33 kbit/s | bloqueado en acc-N |
| Falsos positivos (usuario lento, abonados, NMS) | — | 0 |
| Servicio normal tras el bloqueo | — | unos 92 s (`Timeout` 20 s) |

## Ingeniería de tráfico y gestión del núcleo (T1, T2, S1)

Primero se comprobó que el emulador no era el cuello de botella: por el camino de P1 pasan 4 Mbit/s sin pérdida y el tramo estrecho entrega 1,96 Mbit/s. En cada corrida, el video de 1 Mbit/s arranca primero y 3 s después usu-N2 envía **3 Mbit/s UDP** hacia web-2, que el IGP también manda por el tramo estrecho. En T1 se retiran las rutas hacia los túneles y el video sigue al IGP; en T2 va por el túnel. Se hicieron tres corridas de cada uno (Tabla 8).

: Tabla 8. Video bajo congestión, sin y con ingeniería de tráfico.

| | T1 (sin TE) | T2 (con TE) |
|---|---|---|
| Camino del video | PE-Sur (tramo de 2 Mbit/s) | P1 (`Tunnel0`, 1,5 Mbit/s RSVP) |
| Pérdida del video (3 corridas) | 50,1 % · 49,0 % · 45,3 % (media **48,1 %**) | **0 % · 0 % · 0 %** |
| *Jitter* del video | 2,8–3,8 ms | 2,4–4,0 ms |
| Carga recibida por web-2 (de 3 Mbit/s) | 1,45–1,50 Mbit/s | 1,87–1,89 Mbit/s |

La pérdida media de T1 es el promedio de las tres corridas:

$$\bar{p}_{T1} = \frac{50{,}1 + 49{,}0 + 45{,}3}{3} = \frac{144{,}4}{3} \approx 48{,}1\ \%$$

En T1, el video y la carga compiten por los 2 Mbit/s del tramo estrecho y se reparten las pérdidas. En T2 el video va por P1 con su reserva y no pierde ningún paquete. Además, la carga mejora (de unos 1,5 a unos 1,9 Mbit/s), porque ya no comparte el tramo con el video. La ingeniería de tráfico no solo protege al tráfico elegido: también usa mejor la capacidad de la red.

![Figura 8. T2: con el túnel, el video va por P1 y no pierde paquetes aunque el tramo estrecho siga saturado.](../informe_instalacion/capturas_doc/58_t2_video_con_te.png){width=90%}

**S1, falla de un enlace bajo el túnel.** Con el video en curso se apagó Gi1/0 de PE-Norte, el primer salto de `Tunnel0`. El router envió al NMS un *trap* SNMPv3 *linkDown*, que viajó cifrado por la red de gestión, y el túnel pasó a su opción dinámica por PE-Sur. El video perdió **44 paquetes de 5180 (0,85 %)**, todos en el mismo segundo, lo que equivale a un corte de unos 0,5 s. Al restaurar el enlace, `mpls traffic-eng reoptimize` devolvió el túnel a su ruta por P1 (Figura 9).

![Figura 9. S1: *trap* linkDown recibido y descifrado por el NMS, `Tunnel0` en la opción dinámica y pérdidas del video concentradas en un segundo.](../informe_instalacion/capturas_doc/59_s1_falla_enlace_tunel.png){width=90%}

Los cuatro routers y el sw-Sur se gestionan solo por su interfaz de gestión, con **SNMPv3 *authPriv*** (SHA + AES-128), una ACL que limita el acceso al NMS y un *engineID* fijo por equipo para que el receptor pueda descifrar los *traps*. Una consulta con una clave errónea falla en la autenticación. Los cinco equipos están en `up` en Prometheus y su tráfico por enlace se ve en la fila «Núcleo» de Grafana.

## Auditoría de la zona L2 (A0–A4)

La zona Sur se trabajó como una auditoría. Primero se atacó el sw-Sur con su configuración de fábrica (línea base). Luego se aplicaron los controles y se repitieron los mismos ataques. Un script lanza cada ataque desde atk-L2 con Scapy, toma la evidencia del switch, de la víctima y del gateway, y arma la tabla *control → evidencia → resultado* (Tabla 9). Antes de los ataques se verifica que usu-S1 sigue navegando hacia web-1 a través del núcleo (HTTP 200).

: Tabla 9. Resultado de la auditoría L2.

| # | Ataque | Control | Línea base | Endurecido |
|---|---|---|---|---|
| A0 | Salto al plano de gestión (IP 132.1.2.x → API de ONOS) | VLAN 10 (datos) ≠ VLAN 99 (gestión) | HTTP 200: controlador expuesto | HTTP 000 |
| A1 | ARP *spoofing* entre usu-S1 y el gateway | DAI + ACL ARP estática | víctima y gateway envenenados | 20/20 respuestas falsas descartadas |
| A2 | BPDU de prioridad 0 (raíz falsa) | BPDU Guard + PortFast; Root Guard en el uplink | el atacante pasa a ser la raíz | puerto en *err-disable*, *trap* al NMS, vuelve solo a los 30 s |
| A3 | Inyección LLDP (vecino «CORE-FALSO») | LLDP solo en el uplink | el vecino falso aparece | sin vecino falso |
| A4 | *MAC flooding* (3000 MAC aleatorias) | *port-security* (1 MAC *sticky*, *restrict*) | tabla MAC de 14 a 3014 entradas | tabla sin cambios, 3000 violaciones |

**El hallazgo más grave (A0) no estaba en el plan.** Con la configuración de fábrica, todos los puertos del sw-Sur estaban en la VLAN 1, incluido el que va al switch de gestión. La LAN de abonados del Sur y el plano de gestión eran un solo dominio de difusión. Bastó con que el atacante se pusiera una dirección 132.1.2.x para llegar por Capa 2 a la API de ONOS, sin pasar por ningún router ni por la ACL `PROTEGE-GESTION`. Ese ataque entrega el controlador de toda la red SDN. Separar la gestión en su propia VLAN lo cerró.

![Figura 10. A0 y A1 contra el switch endurecido: el atacante ya no alcanza a ONOS y DAI descarta las 20 respuestas ARP falsas; víctima y gateway conservan las MAC reales.](../informe_instalacion/capturas_doc/74_a0_a1_gestion_y_arp_spoofing.png){width=90%}

Los controles se ajustaron para no dejar sin servicio al abonado legítimo. En A4, el modo *restrict* descarta y cuenta las tramas con otra MAC, pero no apaga el puerto. En A2, el puerto que recibe una BPDU se apaga, el NMS recibe el *trap* y la recuperación automática lo levanta a los 30 s (Figura 11). La prueba se repitió después de reiniciar el switch y dio el mismo resultado, de modo que los controles persisten.

![Figura 11. A2: con la primera BPDU falsa, Gi0/3 pasa a *err-disabled*; la raíz sigue siendo sw-Sur, el NMS recibe el *trap* y el puerto se recupera solo.](../informe_instalacion/capturas_doc/76_a2_bpdu_guard_y_trap.png){width=90%}

# Discusión

**Respuesta a las preguntas planteadas en el avance.**

1. *¿Bastan las estadísticas de flujo de OpenFlow para separar un ataque lento de un cliente legítimo?* Sí, si `fwd` crea un flujo por conexión. La firma combinada (muchas conexiones, largas, casi vacías y sin respuesta del servidor) separó al atacante (más de 330 conexiones lentas) de todos los orígenes legítimos (34 como máximo), incluido el usuario lento (7 como máximo), sin capturar paquetes ni instalar agentes en los hosts.
2. *¿Cuánto tarda el ciclo completo?* La detección y el bloqueo tardan unos 30 s, fijados por la edad mínima D y el intervalo de cabeceras del atacante. La recuperación del servicio la fija el servidor: ⌈conexiones / *workers*⌉ × `Timeout`. La red corta el ataque, pero no puede vaciar las colas de Apache.
3. *¿Cómo influye el intervalo de sondeo?* Entre 5 y 10 s no cambia el tiempo de detección. A 30 s el detector se vuelve impreciso, porque el sondeo queda más espaciado que la ventana que define una conexión viva.

**La defensa en la red y la del servidor se complementan.** El avance planteaba compararlas. El bloqueo en el controlador protege a todos los servidores a la vez y detiene el ataque en el borde, antes del núcleo, pero no libera las conexiones ya abiertas. Bajar el `Timeout` del servidor no detiene el ataque por sí solo (sigue siendo mayor que el intervalo de cabeceras), pero acorta la recuperación de unos 200 s a unos 92 s. Se usó la directiva `Timeout` y no `mod_reqtimeout` porque permite modelar la recuperación con una fórmula simple. El estudio de `mod_reqtimeout` queda como trabajo futuro.

**Límites del trabajo.**

- El detector es por IP de origen: un ataque distribuido desde muchos orígenes, cada uno por debajo de N, no lo activaría.
- Los umbrales se calibraron con un solo perfil de ataque (`slowhttptest -H`). Variantes como *Slow POST* o *Slow Read* tienen otra firma.
- IOSvL2 no emula `storm-control` ni los *traps* de *port-security*. Los eventos de Capa 2 llegan al NMS como *traps* de *syslog*.
- La red está emulada. Los tiempos absolutos de los routers Dynamips no son los de un equipo físico, aunque el tramo estrecho se verificó con 1,96 Mbit/s medidos.

# Conclusiones

1. Se implementó y verificó una red de banda ancha híbrida que cumple los cuatro requisitos del sílabo: auditada en Capa 2, monitoreada con SNMPv3 y con un IDS por flujos, con núcleo MPLS/RSVP-TE y con su acceso y centro de datos gestionados por ONOS.
2. Un ataque Slowloris de 33 kbit/s basta para dejar sin servicio a un servidor Apache con su configuración de fábrica, y un monitoreo por caudal no lo distingue de un abonado normal. Hay que mirar las conexiones, no el volumen.
3. Las estadísticas de flujo de OpenFlow, leídas por la API de ONOS, bastan para detectar el ataque. El detector bloqueó al atacante en su switch de borde a los 29,5 s, sin falsos positivos, con N = 80, D = 20 s y T = 5 s, y con un margen de 2,3 veces sobre el peor caso legítimo.
4. El tiempo de recuperación del servicio depende del servidor, no de la red: ⌈conexiones / *workers*⌉ × `Timeout`. Con `Timeout` = 20 s, la mediana del tiempo de respuesta durante el ataque bajó de 10 s a 0,11 s. La defensa en el controlador y el ajuste del servidor se complementan.
5. La ingeniería de tráfico con RSVP-TE protegió al video bajo congestión (pérdida de 48,1 % a 0 %) y, ante la falla de un enlace, el túnel se reencaminó con un corte de unos 0,5 s, notificado al NMS por un *trap* SNMPv3 cifrado.
6. Un switch L2 con su configuración de fábrica es vulnerable a los cinco ataques auditados. El más grave fue el salto al plano de gestión, que exponía el controlador SDN. Con VLAN separadas, DAI, BPDU Guard, Root Guard, LLDP solo en el uplink y *port-security*, los cinco quedaron frenados, con evidencia en el switch y en el NMS.

# Trabajo futuro

- Extender el detector a ataques distribuidos, agregando por servidor de destino además de por origen.
- Agregar un IDS clásico (Suricata) con un espejo de puerto en el centro de datos y compararlo con el detector por flujos.
- Probar la defensa durante una falla del núcleo, para verificar que el bloqueo se mantiene mientras los túneles se reencaminan.
- Evaluar `mod_reqtimeout` y las variantes *Slow POST* y *Slow Read*.

# Referencias

::: {#refs}
:::
