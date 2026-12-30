# Guion — Sustentación del Capstone · Redes de Banda Ancha (semana 16)

> **Docente:** Daniel Díaz Ataucuri · evalúa **informe + presentación + demostración en vivo**.
> **≈ 26 min (+ 4 opcionales):** 15:40 de exposición + ≈ 10 min de laboratorio en vivo de la
> Capa 1 (Gerson) + 20 s de cierre. **Si alcanza el tiempo**, demos cortas de la Capa 2 (Juan David)
> y la Capa 3 (Tiaggo), 2 min cada una, antes del cierre. Luego, preguntas.
> Hablan los 3. ~130 palabras/min. El texto en *cursiva* es lo que se dice (de memoria, mirando
> al profe, no leyendo la pantalla). Todo número sale de [`resumen.md`](resumen.md).
> Mensaje que el profe debe llevarse: **la red detecta y bloquea el ataque sola, sin un operador en medio.**
> Numeración = deck del sitio, 21 láminas: `/presentations/capstone-banda-ancha` (tecla `N` muestra
> el guion corto de cada lámina; tecla `O`, el índice).

| Integrante | Láminas | Tiempo de teoría | En la demo |
|---|---|---|---|
| **Gerson** | 1 Portada · 19 Laboratorio en vivo · 20 Cierre | 0:00–0:30 · demo · cierre ≈ **0:50** de teoría | **Laboratorio de la Capa 1 completo** (D1–D6, ampliado con [`demo_tecnica.md`](demo_tecnica.md) T1–T9): maneja la laptop y narra todo, ≈ 10 min |
| **Juan David** | 7–11 Detector y E1–E5 · 12–14 Núcleo MPLS/RSVP-TE y SNMPv3 · 18 (conclusiones 1 y 2) | 5:10–12:15 · 14:40–15:20 ≈ **7:45** | **Si alcanza el tiempo:** D7, video por el túnel RSVP-TE (Capa 2) |
| **Tiaggo** | 2–6 Problema, antecedentes, topología, funciones, GNS3 · 15–16 Auditoría L2 · 17 Límites · 18 (conclusión 3) | 0:30–5:10 · 12:15–14:40 · 15:20–15:40 ≈ **7:25** | **Si alcanza el tiempo:** D8, ataques L2 contra sw-Sur (Capa 3) |

> Si el tiempo se va: **el laboratorio de la Capa 1 no se recorta.** Primero se omiten D7 y D8;
> luego se comprime la lámina 6 (solo "22 nodos, todo por scripts"), la 10 (solo el 10 s → 0,11 s)
> y la 17 (solo los dos límites).

---

## ⏱️ 1 — Portada · Gerson (0:00 – 0:30)

*"Buenas tardes, ingeniero. Somos Gerson, Juan David y Tiaggo. Nuestro Capstone es una red de
banda ancha híbrida —núcleo MPLS con ingeniería de tráfico, acceso y centro de datos SDN con
ONOS, una zona L2 legada y gestión fuera de banda— que se defiende sola de un tipo de ataque
que el monitoreo tradicional no ve: la denegación de servicio lenta. Al final lo vamos a ver
funcionando en vivo. Empieza Tiaggo con el problema."*

## ⏱️ 2 — El problema: un DoS que no se ve · Tiaggo (0:30 – 1:40)

*"Un ataque Slowloris no inunda la red. Abre cientos de conexiones HTTP al servidor y las
mantiene vivas mandando una cabecera incompleta cada pocos segundos. Apache dedica un worker a
cada conexión y, de fábrica, tiene como máximo 150. Cuando el atacante los ocupa todos, los
usuarios legítimos ya no son atendidos."*

*"Lo peligroso es lo poco que gasta: en nuestras pruebas, 33 kilobits por segundo. Eso es casi
ocho veces menos que el enlace de 256 kilobits de nuestro usuario más lento. Un monitoreo por
caudal de interfaz —el típico dashboard de tráfico— no lo distingue de un abonado normal. Y el
escenario SDN de la última tarea, del que partimos, reenviaba cualquier tráfico sin ninguna
defensa."*

> Señalar en el diagrama cómo se llenan los 150 workers y la petición legítima que caduca.

## ⏱️ 3 — Antecedentes y nuestra extensión · Tiaggo (1:40 – 2:40)

*"Revisamos dos trabajos recientes. Rahman y colegas, 2026, detectan este ataque por
características de flujo —duración, tasa, tiempo entre paquetes— y no por volumen; esa es la
base de nuestro método. Reed y colegas, 2025, muestran que bastan modelos livianos con pocos
atributos; además usan el mismo banco que nosotros, Apache 2.4 en Ubuntu 20.04 con 150 workers,
y advierten que los clientes lentos legítimos generan falsos positivos."*

*"Nuestro aporte es llevar esa firma al controlador SDN, que ya tiene contadores por flujo, y
cerrar el lazo: no solo detectar, sino bloquear automáticamente al atacante. Por eso pusimos un
usuario lento a propósito, para comprobar que no lo bloqueamos. Ahora, cómo es la red."*

## ⏱️ 4 — Topología híbrida · Tiaggo (2:40 – 3:50)

*"La red tiene cuatro dominios, como un operador real. Al centro, el núcleo MPLS: un anillo de
cuatro routers C7200 con OSPF, LDP y túneles RSVP-TE. A la izquierda arriba, la zona Norte, de
abonados, con un Open vSwitch controlado por ONOS; ahí está el atacante, atk-N. A la derecha, el
centro de datos, también SDN, con los dos servidores web y el de video. Abajo, la zona Sur, que
representa la parte que todavía no migró a SDN: un switch Cisco L2 con un usuario lento y otro
atacante."*

*"Y arriba, la decisión de diseño más importante: el plano de gestión va fuera de banda. OpenFlow
entre ONOS y los switches, y SNMP entre el NMS y los routers, viajan por su propio switch. Así, ni
el ataque ni la congestión pueden cortar al controlador. Una ACL en los bordes impide que los
abonados lleguen a esa red."*

## ⏱️ 5 — Funciones y pruebas · Tiaggo (3:50 – 4:30)

*"Cada función de esta red tiene un experimento y un número. La auditoría de Capa 2: 5 de 5
ataques frenados. El monitoreo SNMPv3: 5 equipos en up. El IDS por flujos: detección a los 30
segundos sin falsos positivos. El núcleo con RSVP-TE: la pérdida del video de 48 a 0 %. Y la
gestión con ONOS: el bloqueo automático en el borde. El escenario SDN del que partimos solo tenía
la última fila."*

## ⏱️ 6 — Implementado en GNS3 · Tiaggo (4:30 – 5:10)

*"Así se ve en GNS3: 22 nodos y 31 enlaces, en una GNS3 VM con 8 vCPU y 18 GB en un servidor
Proxmox al que entramos por VPN. Todo se construye por scripts contra la API de GNS3, así que es
reproducible, y se trabajó por capas: cada capa terminó verificada antes de la siguiente. En
ONOS, la aplicación fwd está configurada para crear un flujo por cada conexión TCP; por defecto
crea uno por par de MAC. Ese detalle es lo que hace posible el detector, que explica Juan David."*

## ⏱️ 7 — El detector: un lazo cerrado con ONOS · Juan David (5:10 – 6:30)

*"El detector corre en el NMS y cierra un lazo con el controlador. Cada 5 segundos le pide a ONOS
todos los flujos por la API REST. Para cada conexión al puerto 80 se pregunta tres cosas: ¿está
viva, creció en los últimos 25 segundos?; ¿es vieja, sigue mandando bytes con más de 20 segundos
de edad?; ¿está casi vacía, menos de 50 bytes por segundo y sin respuesta del servidor? Si un
mismo origen junta 80 conexiones así, el detector hace un POST a la aplicación ACL de ONOS con la
IP y la acción DENY, y ONOS instala el descarte en el switch de borde del atacante."*

*"La firma junta tres rasgos que un cliente normal no reúne a la vez: muchas conexiones, largas
y vacías. El usuario lento tiene conexiones largas, pero pocas y con respuesta. Todo queda
registrado en JSON y en Prometheus, y el bloqueo se retira con un solo DELETE."*

> Señalar el lazo en el orden en que se dibuja: GET → firma → POST → drop en acc-N.

## ⏱️ 8 — E1–E3: impacto y detección · Juan David (6:30 – 7:30)

*"Medimos con experimentos repetibles. El ataque: 400 conexiones, 50 por segundo, una cabecera
cada 10 segundos. Sin ataque, los abonados reciben la página en una décima de segundo. Con el
ataque y sin defensa, en menos de 20 segundos se ocupan los 150 workers y todas las peticiones
caducan a los 10 segundos; el otro servidor, no atacado, sigue bien."*

*"En la gráfica, la línea terracota es el atacante: pasa de 0 a 400 conexiones lentas. La teal es el
máximo entre todos los orígenes legítimos: nunca pasa de 34. Lo detectamos a los 30 segundos, y
no es casualidad: es la edad mínima, 20 segundos, más la siguiente cabecera, 10 segundos."*

## ⏱️ 9 — E4 / E4b: bloqueo y recuperación · Juan David (7:30 – 8:20)

*"En modo bloquear, el detector cortó el ataque a los 29,5 segundos, sin bloquear a ningún
legítimo. Pero miren abajo: el servicio no vuelve al instante; las conexiones bajan por escalones
de unos 150. ¿Por qué? Las conexiones que no caben en los 150 workers esperan en la cola del
sistema operativo. Tras el bloqueo el atacante ya no manda nada, pero Apache no lo sabe: cada
tanda tarda un Timeout en caducar."*

*"Lo modelamos: techo de 400 entre 150, por el Timeout. Con 60 segundos, 180 segundos; medimos
unos 200. Con 20 segundos, 60; medimos unos 92. Y con Timeout 20, la mediana del tiempo de
respuesta durante el ataque bajó de 10 segundos a 0,11. Conclusión: la red corta el ataque, el
servidor fija la recuperación. Las dos defensas se complementan."*

## ⏱️ 10 — Lo que ve el abonado · Juan David (8:20 – 8:40)

*"Esto es lo que vive el abonado. Sin defensa, la petición caduca a los 10 segundos durante todo el
ataque. Con el detector y Timeout 20, vuelve a décimas de segundo: la mediana de los abonados
durante el ataque bajó de 10 segundos a 0,11. Y ningún legítimo fue bloqueado, tampoco el usuario
lento."*

## ⏱️ 11 — E5: umbrales y falsos positivos · Juan David (8:40 – 9:30)

*"¿Por qué 80? Repetir el ataque para cada combinación habría tomado horas, así que grabamos los
91 ciclos de flujos de E2 y los pasamos por la misma función del detector con 45 combinaciones.
Hallazgo: bajo ataque, los legítimos también parecen lentos, porque reintentan cerrar; la sonda
del NMS llegó a 34, muy cerca del umbral inicial de 40. Con N 80, D 20 y T 5 detectamos igual de
rápido, sin falsos positivos y con un margen de 80 sobre 34, unas 2,3 veces. Si el sondeo se
espacia a 30 segundos, el máximo legítimo sube a 103: el detector se confunde. Y el usuario
lento nunca pasó de 7. Ahora, el núcleo que une todo esto."*

## ⏱️ 12 — Núcleo MPLS con ingeniería de tráfico · Juan David (9:30 – 10:30)

*"El núcleo es el anillo de la Tarea 04 con roles de operador: PE-Norte, P1, PE-DC y PE-Sur, con
OSPF y MPLS con LDP. Para que la ingeniería de tráfico tenga sentido forzamos un conflicto: con
estos costos, el camino por PE-Sur suma 10 y el camino por P1 suma 20, así que el IGP manda todo
por PE-Sur, y ahí limitamos un tramo a 2 megabits con shaping."*

*"El video, de 1 megabit, no sigue al IGP: va por túneles RSVP-TE con ruta explícita por P1 y 1,5
megabits reservados en cada salto, con una opción dinámica de respaldo. Solo el video entra al
túnel, por una ruta estática /32."*

## ⏱️ 13 — T1 / T2: el video bajo congestión · Juan David (10:30 – 11:20)

*"Primero comprobamos que el emulador no era el cuello: por P1 pasan 4 megabits sin pérdida y el
tramo estrecho entrega 1,96. Luego, con el video corriendo, otro usuario manda 3 megabits UDP por
el mismo tramo. Sin túnel, T1, el video perdió 50, 49 y 45 %: 48,1 % de media. Con túnel, T2, 0 %
en las tres corridas. Y algo más: la carga también mejoró, de 1,5 a 1,9 megabits, porque ya no
compartía el tramo con el video. La ingeniería de tráfico protege al tráfico elegido y además usa
mejor la red."*

## ⏱️ 14 — S1 y gestión SNMPv3 · Juan David (11:20 – 12:15)

*"Después probamos una falla: con el video en curso apagamos el primer enlace del túnel. El router
mandó al NMS un trap SNMPv3 linkDown, cifrado, por la red de gestión, y el túnel pasó solo a su
opción dinámica. El video perdió 44 paquetes de 5180, 0,85 %, todos en el mismo segundo: un corte
de medio segundo. Al restaurar, el túnel volvió por P1."*

*"Todos los equipos se gestionan solo por su interfaz de gestión con SNMPv3 authPriv, SHA y
AES-128, una ACL que solo deja entrar al NMS y un engineID fijo para poder descifrar los traps.
Los cinco equipos están en up en Prometheus. Tiaggo sigue con la zona Sur."*

## ⏱️ 15 — Auditoría L2: antes y después · Tiaggo (12:15 – 13:15)

*"La zona Sur la trabajamos como una auditoría: atacamos el switch con su configuración de fábrica,
aplicamos los controles y repetimos exactamente los mismos ataques, con un script que guarda la
evidencia del switch, de la víctima y del gateway. ARP spoofing: de fábrica la víctima y el gateway
quedaron envenenados; con DAI se descartaron las 20 respuestas falsas. BPDU con prioridad 0: el
atacante se volvía raíz; con BPDU Guard el puerto se apaga, llega un trap al NMS y vuelve solo a
los 30 segundos. LLDP falso: desaparece. MAC flooding: la tabla pasaba de 14 a 3014 entradas; con
port-security no cambia y cuenta 3000 violaciones. Cinco de cinco vulnerables; cinco de cinco
frenados, también después de reiniciar el switch."*

## ⏱️ 16 — El hallazgo A0 · Tiaggo (13:15 – 14:00)

*"El hallazgo más grave no estaba en el plan. De fábrica, todos los puertos del switch estaban en
la VLAN 1, incluido el que va al switch de gestión. La LAN de abonados y el plano de gestión eran
un solo dominio de difusión. Bastó con que el atacante se pusiera una IP de gestión para llegar por
Capa 2 a la API de ONOS: HTTP 200, sin pasar por ningún router ni por la ACL. Eso es entregar el
controlador de toda la red SDN. Separar la gestión en la VLAN 99 lo cerró: HTTP 000."*

## ⏱️ 17 — Límites y trabajo futuro · Tiaggo (14:00 – 14:40)

*"Somos claros con los límites. El detector trabaja por IP de origen: un ataque distribuido, con
cada origen por debajo de 80, no lo activaría. Calibramos con un solo perfil de ataque; Slow POST y
Slow Read tienen otra firma. Y la red está emulada. Como trabajo futuro: agregar por servidor de
destino para ataques distribuidos, comparar con un IDS clásico como Suricata, probar la defensa
durante una falla del núcleo y evaluar mod_reqtimeout. Juan David abre las conclusiones."*

## ⏱️ 18 — Conclusiones · Juan David → Tiaggo (14:40 – 15:40)

- **Juan David (14:40 – 15:00):** *"Primero: un Slowloris de 33 kilobits tumba un Apache de fábrica y
  el monitoreo por caudal no lo ve; hay que mirar conexiones, no volumen. Las estadísticas de flujo
  de ONOS bastan: bloqueo a los 29,5 segundos, sin falsos positivos, con margen de 2,3. Y la
  recuperación la fija el servidor."*
- **Juan David (15:00 – 15:20):** *"Segundo: RSVP-TE protegió al video, de 48,1 a 0 % de pérdida,
  y ante una falla el corte fue de medio segundo, avisado por un trap SNMPv3 cifrado."*
- **Tiaggo (15:20 – 15:40):** *"Tercero: un switch de fábrica cayó ante los cinco ataques, y el
  peor exponía al controlador SDN. Con los controles, los cinco quedaron frenados. Ahora Gerson nos
  muestra la red funcionando en vivo."*

---

## 🖥️ 19 — LABORATORIO EN VIVO · Capa 1: Gerson (15:40 – ≈ 25:30)

> **Demo técnica ampliada** (Wireshark, scripts, configuración y logs de los nodos, vid-N y atk-L2, con salidas reales): [`demo_tecnica.md`](demo_tecnica.md) · chuleta `demo_tecnica.pdf`.

> **Gerson se queda en la laptop y narra todo el laboratorio de la Capa 1.** D1–D6 es el esqueleto;
> Gerson lo amplía con [`demo_tecnica.md`](demo_tecnica.md) T1–T9 (topología, OVS/ONOS, Apache, scripts,
> Wireshark y logs), ≈ 10 min. Juan David y Tiaggo no intervienen aquí: retoman en D7 y D8.
>
> **Gerson se queda en la laptop toda la demo.** Ventanas preparadas (ver §0): terminal SSH en la
> GNS3 VM (`ssh gns3-capstone`) con letra grande, Grafana (fila «Servicio web» + fila «Detector
> SDN», *Last 15 minutes*, refresco 5 s) y la topología en GNS3. Los comandos ya están en el
> historial: se recuperan con ↑, nadie teclea a mano delante del profe.

### §0 — Antes de que llame el profe (30 min antes, Gerson)

1. Encender la VM y el proyecto: `python gns3/build_project.py arrancar` desde la PC (reaplica
   `sdn`); luego `python gns3/build_project.py estado`.
2. Checklist (`TODO.md` → *Checklist de demo*): ONOS READY con `fwd` + `acl`; `is_connected: true`
   en los 3 OVS; Prometheus con todos los *targets* en `up`; detector en `MODO=bloquear N=80`.
3. Sin reglas viejas: `nms "curl -s -u onos:rocks -X DELETE http://132.1.2.1:8181/onos/v1/acl/rules"`.
4. web-1 con `Timeout 20` para que la recuperación se vea en ≈ 1,5 min (con 60 tarda ≈ 3–4 min):
   `en web-1 sh -c "sed -i 's/^Timeout .*/Timeout 20/' /etc/apache2/apache2.conf && apache2ctl graceful"`.
5. **Revisar justo antes de exponer** que ningún contenedor Docker perdió sus interfaces (lo que
   tumbó la demo del Lab 09): Stop/Start del nodo si hace falta. Y que **sw-Sur no pierda
   paquetes**: `en usu-S1 ping -c 30 -i 0.3 -q 172.20.2.66` debe dar 0 %; si pierde (pasó tras
   un arranque el 2026-12-14, 10–30 %), Stop/Start de sw-Sur y esperar ~2 min.
6. Dejar en el historial, en este orden, los comandos de D1–D6 y, al final, los de D7 y D8 (abajo).

### D1 · Red normal · Gerson
*"Esta es la red corriendo ahora: 22 nodos en verde. Un abonado del Norte pide la página a web-1:"*
```
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
→ `HTTP 200 en 0.1 s` aprox. *"Responde en una décima. En Grafana: pocos workers ocupados y el
tiempo de respuesta abajo."*

### D2 · Lanzar el ataque · Gerson
```
en atk-N sh -c "mkdir -p /root/ataques; DURACION=240 setsid ataque > /root/ataques/demo.log 2>&1 &"
```
*"Desde atk-N lanzamos el Slowloris contra web-1: 400 conexiones, 50 por segundo, una cabecera cada
10 segundos, durante 4 minutos. Es el mismo ataque de los experimentos. Gasta unos 33 kilobits."*

### D3 · La caída en Grafana · Gerson
*"Miren la fila del servicio web: los workers de web-1 suben a 150, el máximo, y el tiempo de
respuesta de todos los abonados salta a 10 segundos. web-2, que no es atacado, sigue bien."*
```
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
→ `HTTP 000 en 10.0 s` aprox. *"El abonado ya no es atendido: caduca a los 10 segundos."*

### D4 · Bloqueo automático · Gerson
*"Nadie ha tocado nada. A los 30 segundos más o menos, el detector debió decidir:"*
```
nms "sudo grep bloqueo /var/log/detector/eventos.jsonl | tail -n 1"
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/acl/rules"
```
→ `"evento": "bloqueo", "origen": "172.20.1.66", "lentos": 3xx` y la regla `srcIp 172.20.1.66/32`,
`action DENY`. *"Detectó al atacante con más de 300 conexiones lentas y le pidió a ONOS la regla de
descarte, que ya está instalada en acc-N, el switch de borde. En Grafana, la fila del detector:
la curva del atacante cruza el umbral de 80 y el panel de bloqueos se pone en 1."*

### D5 · Recuperación · Gerson
*"Ahora vemos lo que explicamos en E4: las conexiones de web-1 bajan por escalones de unas 150,
porque Apache espera un Timeout por cada tanda. Con Timeout 20, unos 92 segundos en el experimento.
Durante la espera, el atacante sigue intentando, pero sus paquetes mueren en el borde, antes del
núcleo."* (Cuando el tiempo de respuesta en Grafana vuelve abajo:)
```
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
→ `HTTP 200 en 0.1 s` aprox. *"Servicio normal, sin que nadie interviniera."*

### D6 · Dejar limpio · Gerson
```
en atk-N pkill slowhttptest
nms "curl -s -u onos:rocks -X DELETE http://132.1.2.1:8181/onos/v1/acl/rules"
```
*"Paramos el ataque y retiramos el bloqueo con un solo DELETE."* Si queda tiempo: *"Juan David
les muestra el núcleo."* → D7. Si no: *"Volvemos a la presentación."* → Alt+Tab al deck, lámina 20.

### D7 · (Si alcanza el tiempo) Capa 2: video por el túnel RSVP-TE · Juan David narra (≈ 2:00)

> Guion completo y salidas esperadas: [`demo_tecnica.md`](demo_tecnica.md) **T10** (sin S1).
> Gerson teclea desde el historial; Juan David señala la pantalla. Antes: *Start capture* en **PE-Norte ↔ P1**.

**Consola de PE-Norte** (GUI → doble clic):
```
enable
terminal length 0
show mpls traffic-eng tunnels brief | include VIDEO
show ip route 172.20.100.20
show mpls traffic-eng tunnels Tunnel0 | include State:|Explicit Route|OutLabel
show ip rsvp reservation
```
En VM-1:
```
en srv-video tail -3 /var/log/iperf3.log
```
*"vid-N manda un video de 1 megabit a srv-video todo el tiempo. La ruta /32 del servidor de video
sale por el Tunnel0, con la ruta explícita por P1, la etiqueta que muestre OutLabel (hoy 16) y 1,5 megabits reservados. En
srv-video llega 1 megabit con 0 % de pérdida. En Wireshark, el video viaja con esa misma etiqueta MPLS
y RSVP refresca la reserva con PATH y RESV. Es lo que en T2 nos dio 0 % de pérdida bajo congestión."*

### D8 · (Si alcanza el tiempo) Capa 3: ataques L2 contra sw-Sur · Tiaggo narra (≈ 2:00)

> Guion completo y salidas esperadas: [`demo_tecnica.md`](demo_tecnica.md) **T11** (A1, A4 y A0).
> Gerson teclea desde el historial; Tiaggo señala la pantalla. Antes: *Start capture* en **sw-Sur ↔ atk-L2**.

VM-1:
```
en atk-L2 ataque-l2 arp --segundos 12
```
**Consola de sw-Sur** (GUI → doble clic):
```
enable
terminal length 0
show ip arp inspection statistics vlan 10
show logging | include SW_DAI
```
VM-1:
```
en atk-L2 ataque-l2 macflood --tramas 1000
```
Consola de sw-Sur:
```
show port-security interface Gi0/3
```
VM-1:
```
en atk-L2 sh -c 'ip addr add 132.1.2.250/24 dev eth0; curl -s -m 6 -o /dev/null -w "API ONOS: HTTP %{http_code}\n" -u onos:rocks http://132.1.2.1:8181/onos/v1/devices; ip addr del 132.1.2.250/24 dev eth0'
```
*"La zona Sur no es SDN: la defiende el propio switch. ARP spoofing: DAI descarta todas las
respuestas falsas y la víctima sigue viendo la MAC real del gateway. MAC flooding: mil
violaciones y ninguna MAC nueva en la tabla; el puerto sigue arriba. Y el hallazgo A0: el atacante
se pone una IP de gestión e intenta llegar a la API de ONOS: HTTP 000, ya no llega. Volvemos a la
presentación."* → Alt+Tab al deck, lámina 20.

### Plan B (si algo no sale en 15 s, nadie depura delante del profe)

- **No hay VPN / la VM no responde:** Gerson: *"Tenemos la misma prueba grabada"* → video de la
  demo (pendiente de grabar, ver `TODO.md`). Sin video: tecla **Fin** → lámina 21 (anexo:
  Grafana durante E2/E4/E4b) y narrar D1–D5 sobre ella; luego las gráficas de las láminas 8, 9 y 10.
  D7 y D8 se omiten.
- **El ataque no tumba web-1:** revisar `en atk-N cat /root/ataques/demo.log`; si `slowhttptest`
  no arrancó, relanzar D2 una vez.
- **No aparece el bloqueo a los 60 s:** `nms "systemctl is-active detector"`; si está caído,
  `nms "sudo systemctl restart detector"` y decir *"el detector necesita unos ciclos de
  historial"*; si no, plan B.
- **Un nodo Docker sin interfaces:** Stop/Start en GNS3 y repetir el paso.

## 20 — Cierre · Gerson (al terminar la demo)

> La lámina 21 (anexo) no se expone: es el respaldo del plan B.

*"En resumen: una red de operador que, ante un ataque que el monitoreo por caudal no ve, lo
detecta y lo bloquea sola desde el controlador SDN. Muchas gracias, ingeniero; quedamos
atentos a sus preguntas."*

---

## ❓ Preguntas probables

> Las preguntas del detector las toma Juan David porque las expuso. Si se traba, completa Gerson.

| Pregunta | Quién | Respuesta corta |
|---|---|---|
| ¿Por qué no basta un umbral de caudal? | Tiaggo | El ataque usó 33 kbit/s, casi 8 veces menos que el enlace de 256 kbit/s del usuario lento. Por volumen es un abonado más; por conexiones es evidente (más de 330 lentas frente a 34). |
| ¿Por qué tarda 30 s en detectar? ¿Se puede bajar? | Juan David | t ≈ D + intervalo de cabeceras = 20 + 10. Con D = 10 s y N = 40 el barrido da falso positivo en el NMS (máx. legítimo 49). Bajar D cuesta falsos positivos. |
| ¿Por qué N = 80 si el ataque tiene 400? | Juan David | Bajo ataque, los legítimos llegan a 34 «lentas» por los cierres reintentados. 80 deja un margen de 2,3 sin perder velocidad de detección. |
| ¿Por qué el servicio no vuelve apenas se bloquea? | Juan David | Hay 400 conexiones para 150 workers; el resto espera en la cola del kernel y cada tanda tarda un `Timeout`: ⌈400/150⌉ × `Timeout`. La red no puede vaciar las colas de Apache. |
| ¿Por qué no usaron `mod_reqtimeout`? | Gerson | Se usó `Timeout` porque permite modelar la recuperación con una fórmula simple; `mod_reqtimeout` queda como trabajo futuro. En el caso sin defensa se desactivó (Ubuntu lo trae activo). |
| ¿Y un ataque distribuido? | Tiaggo | Es el límite principal: el detector agrupa por IP de origen. Trabajo futuro: agregar también por servidor de destino. |
| ¿Dónde está el IDS que pide el sílabo? | Gerson | `detector.py` es un IDS por flujos de OpenFlow, con respuesta automática. Suricata con espejo de puerto queda como trabajo futuro, para compararlos. |
| ¿En qué se diferencia de un dashboard de monitoreo? | Gerson | El monitoreo mira; nuestro sistema decide y actúa: detecta y bloquea por la API de ONOS sin intervención humana. Grafana es solo la evidencia. |
| ¿Por qué la gestión fuera de banda? | Tiaggo | Para que el ataque o la congestión no corten OpenFlow ni SNMP. Si el canal de control pasa por el plano de datos atacado, el controlador queda ciego justo cuando hace falta. |
| ¿Cómo distingue al usuario lento? | Tiaggo | Tiene conexiones largas, pero pocas y con respuesta del servidor. Nunca pasó de 7 conexiones lentas. |
| ¿Por qué el IGP no va por P1? | Juan David | Costos: por PE-Sur 5 + 5 = 10, por P1 10 + 10 = 20. OSPF elige el menor; forzamos el conflicto a propósito. |
| ¿Por qué mejora también la carga en T2? | Juan David | Porque el video deja de compartir el tramo de 2 Mbit/s: la carga recibida sube de ≈ 1,5 a ≈ 1,9 Mbit/s. |
| ¿Por qué el engineID fijo? | Juan David | Los *traps* v3 *authPriv* se descifran con claves localizadas al engineID del emisor; si cambia, el NMS no puede descifrarlos. |
| En S1, ¿cuánto tardó el túnel en cambiar? | Juan David | El corte que sufrió el video fue de ≈ 0,5 s (44 paquetes de 5180, todos en el mismo segundo, justo tras el *shutdown*). Los 8,1 s de la captura 59 no son el corte: es lo que tarda el script en *ver* el cambio consultando por consola (sondeo); el tráfico ya iba por la opción dinámica mucho antes. |
| ¿Por qué A0 es el más grave? | Tiaggo | Porque entrega el controlador de toda la red SDN: con la API de ONOS se puede reprogramar cualquier switch. Y saltaba la ACL de los routers porque iba por Capa 2. |
| ¿Por qué *restrict* y no *shutdown* en port-security? | Tiaggo | Para no dejar sin servicio al abonado legítimo: descarta y cuenta las tramas con otra MAC sin apagar el puerto. |
| ¿Es reproducible? | Tiaggo | Sí: todo se construye por scripts contra la API de GNS3 (`build_project.py`), por capas, y se probó un ciclo completo de apagado y reinicio. |
