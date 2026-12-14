// Guion exacto de la sustentación del Capstone (Redes de Banda Ancha, semana 16). 3 integrantes.
// Compilar (desde expo/): typst compile guion_completo.typ
// Solo nombres de pila: los datos completos del grupo viven en privado/.
#set document(title: "Guion exacto — Sustentación del Capstone")
#set page(paper: "a4", margin: (x: 0.75cm, y: 0.7cm), columns: 2,
  footer: context [#set text(6.5pt); Guion exacto · Capstone · Redes de Banda Ancha (3 integrantes) · semana 16 #h(1fr) #counter(page).display("1 / 1", both: true)])
#set columns(gutter: 0.55cm)
#set text(font: ("Calibri", "Segoe UI"), size: 8.2pt, lang: "es", hyphenate: true)
#set par(justify: true, leading: 0.48em, spacing: 0.55em)
#show raw: set text(font: "Consolas", size: 7.4pt)
#show raw.where(block: true): set par(justify: false)
#show table: set par(justify: false)
#set heading(numbering: none)
#show heading: set text(fill: black)
#show heading.where(level: 1): it => block(above: 0.7em, below: 0.35em, width: 100%,
  fill: luma(225), inset: (x: 3pt, y: 2.5pt), text(size: 9.4pt, weight: "bold", it.body))
#show heading.where(level: 2): it => block(above: 0.6em, below: 0.3em, text(size: 8.9pt, weight: "bold", it.body))
#set list(spacing: 0.4em, indent: 0.2em, body-indent: 0.4em)
#set enum(spacing: 0.4em, indent: 0.2em, body-indent: 0.4em)

#let di(q, t) = block(above: 0.45em, below: 0.45em)[*#q:* «#t»]
#let cmd(t) = block(fill: luma(235), stroke: 0.5pt + luma(150), inset: (x: 4pt, y: 3pt), radius: 1.5pt,
  width: 100%, above: 0.4em, below: 0.4em, raw(t, block: true))
#let sal(t) = block(stroke: (left: 1.6pt + luma(110)), inset: (left: 4pt, y: 1.5pt), width: 100%,
  above: 0.35em, below: 0.4em, text(size: 7.1pt, raw(t, block: true)))
#let acc(t) = block(above: 0.35em, below: 0.35em)[▸ _#t _]
#let ojo(t) = block(above: 0.35em, below: 0.4em, inset: 3pt, stroke: 0.5pt + luma(120), width: 100%)[*Si falla:* #t]
#let pr(q, quien, r) = block(above: 0.5em, below: 0.5em)[*#q* (#quien) «#r»]

#place(top, scope: "parent", float: true, clearance: 0.4em)[
  #align(center)[#text(size: 12.5pt, weight: "bold")[Guion exacto — Sustentación del Capstone: red de banda ancha híbrida MPLS + SDN con defensa automática ante DoS lentos]\
  #text(size: 8pt)[Redes de Banda Ancha · Docente: Daniel Díaz Ataucuri · semana 16 · *≈ 26 min: 15:40 de exposición + ≈ 10 min de laboratorio en vivo (Capa 1) + cierre; +4 min si alcanza (Capas 2 y 3) · 3 integrantes*]]
  #v(-0.2em)
  #table(columns: (auto, 1.5fr, auto, 1fr), inset: (x: 3pt, y: 2pt), stroke: 0.4pt + luma(140),
    fill: (_, r) => if r == 0 { luma(220) },
    [*Quién*], [*Láminas que explica*], [*Tiempo*], [*En la demo*],
    [Gerson], [1 Portada · 19 Laboratorio en vivo · 20 Cierre], [0:00–0:30 · demo · cierre], [*Laboratorio de la Capa 1* (D1–D6 + T1–T9, ≈ 10 min): teclea y narra todo],
    [Juan David], [7–11 Detector y E1–E5 #h(0.4em)+#h(0.4em) 12–14 Núcleo MPLS/RSVP-TE, T1/T2, S1 y SNMPv3 · 18 (conclusiones 1 y 2)], [5:10–12:15 · 14:40–15:20 (≈ 7:45)], [*Si alcanza:* D7, video por el túnel (Capa 2)],
    [Tiaggo], [2–6 Problema, antecedentes, topología, funciones, GNS3 #h(0.4em)+#h(0.4em) 15–16 Auditoría L2 y A0 · 17 Límites · 18 (conclusión 3)], [0:30–5:10 · 12:15–14:40 · 15:20–15:40 (≈ 7:25)], [*Si alcanza:* D8, ataques L2 contra sw-Sur (Capa 3)],
  )
  #text(size: 7.8pt)[*Cómo leer esto:* lo que va entre «comillas» se *dice tal cual* (de memoria, mirando al profe). La caja gris es lo que se *teclea* en la terminal de la GNS3 VM (ya está en el historial: se recupera con ↑ y *Enter*). La barra a la izquierda es lo que *debe aparecer*. ▸ son acciones. *Mensaje central:* la red detecta y bloquea el ataque sola, sin un operador en medio. Si el tiempo se va, *el laboratorio de la Capa 1 no se recorta*: primero se omiten D7 y D8; luego se comprimen las láminas 6, 10 y 17. Deck: `/presentations/capstone-banda-ancha` (21 láminas; *N* guion corto, *O* índice).]
]

= 0 · Antes de que llame el profe (Gerson, 30 min antes)

+ VM y proyecto arriba: desde la PC `python gns3/build_project.py arrancar` (reaplica `sdn`) y luego `python gns3/build_project.py estado`.
+ Checklist de `TODO.md`: ONOS READY con `fwd` + `acl`; `is_connected: true` en los 3 OVS; Prometheus con todos los _targets_ en `up`; detector en `MODO=bloquear`, `N=80`.
+ Sin reglas viejas: #cmd("nms \"curl -s -u onos:rocks -X DELETE http://132.1.2.1:8181/onos/v1/acl/rules\"")
+ web-1 con `Timeout 20` (recuperación ≈ 1,5 min; con 60 tarda ≈ 3–4 min): #cmd("en web-1 sh -c \"sed -i 's/^Timeout .*/Timeout 20/' /etc/apache2/apache2.conf && apache2ctl graceful\"")
+ *Justo antes de exponer:* revisar que ningún nodo Docker perdió sus interfaces (lo que tumbó la demo del Lab 09). Stop/Start del nodo si hace falta.
+ Ventanas: terminal SSH en la GNS3 VM (`ssh gns3-capstone`) con letra grande y los comandos D1–D8 en el historial; Grafana con las filas «Servicio web» y «Detector SDN», _Last 15 minutes_, refresco 5 s; GNS3 con la topología. Deck en pantalla completa (*F*), lámina 1.

= 1 · Portada — Gerson (0:00 – 0:30)

#di[Gerson][Buenas tardes, ingeniero. Somos Gerson, Juan David y Tiaggo. Nuestro Capstone es una red de banda ancha híbrida —núcleo MPLS con ingeniería de tráfico, acceso y centro de datos SDN con ONOS, una zona L2 legada y gestión fuera de banda— que se defiende sola de un tipo de ataque que el monitoreo tradicional no ve: la denegación de servicio lenta. Al final lo vamos a ver funcionando en vivo. Empieza Tiaggo con el problema.]
#acc[→ lámina 2]

= 2 · El problema: un DoS que no se ve — Tiaggo (0:30 – 1:40)

#di[Tiaggo][Un ataque Slowloris no inunda la red. Abre cientos de conexiones HTTP al servidor y las mantiene vivas mandando una cabecera incompleta cada pocos segundos. Apache dedica un worker a cada conexión y, de fábrica, tiene como máximo 150. Cuando el atacante los ocupa todos, los usuarios legítimos ya no son atendidos.]
#acc[Señalar cómo se llenan las ranuras y la petición del abonado que caduca.]
#di[Tiaggo][Lo peligroso es lo poco que gasta: en nuestras pruebas, 33 kilobits por segundo. Eso es casi ocho veces menos que el enlace de 256 kilobits de nuestro usuario más lento. Un monitoreo por caudal de interfaz —el típico dashboard de tráfico— no lo distingue de un abonado normal. Y el escenario SDN de la última tarea, del que partimos, reenviaba cualquier tráfico sin ninguna defensa.]
#acc[→ lámina 3]

= 3 · Antecedentes y nuestra extensión — Tiaggo (1:40 – 2:40)

#di[Tiaggo][Revisamos dos trabajos recientes. Rahman y colegas, 2026, detectan este ataque por características de flujo —duración, tasa, tiempo entre paquetes— y no por volumen; esa es la base de nuestro método. Reed y colegas, 2025, muestran que bastan modelos livianos con pocos atributos; además usan el mismo banco que nosotros, Apache 2.4 en Ubuntu 20.04 con 150 workers, y advierten que los clientes lentos legítimos generan falsos positivos.]
#di[Tiaggo][Nuestro aporte es llevar esa firma al controlador SDN, que ya tiene contadores por flujo, y cerrar el lazo: no solo detectar, sino bloquear automáticamente al atacante. Por eso pusimos un usuario lento a propósito, para comprobar que no lo bloqueamos. Ahora, cómo es la red.]
#acc[→ lámina 4]

= 4 · Topología híbrida — Tiaggo (2:40 – 3:50)

#di[Tiaggo][La red tiene cuatro dominios, como un operador real. Al centro, el núcleo MPLS: un anillo de cuatro routers C7200 con OSPF, LDP y túneles RSVP-TE. Arriba a la izquierda, la zona Norte, de abonados, con un Open vSwitch controlado por ONOS; ahí está el atacante, atk-N. A la derecha, el centro de datos, también SDN, con los dos servidores web y el de video. Abajo, la zona Sur, la parte que todavía no migró a SDN: un switch Cisco L2 con un usuario lento y otro atacante.]
#di[Tiaggo][Y arriba, la decisión de diseño más importante: la gestión va fuera de banda. OpenFlow entre ONOS y los switches, y SNMP entre el NMS y los routers, viajan por su propio switch. Así, ni el ataque ni la congestión pueden cortar al controlador. Una ACL en los bordes impide que los abonados lleguen a esa red.]
#acc[→ lámina 5]

= 5 · Funciones y pruebas — Tiaggo (3:50 – 4:30)

#di[Tiaggo][Cada función de esta red tiene un experimento y un número. La auditoría de Capa 2: 5 de 5 ataques frenados. El monitoreo SNMPv3: 5 equipos en up. El IDS por flujos: detección a los 30 segundos sin falsos positivos. El núcleo con RSVP-TE: la pérdida del video de 48 a 0 %. Y la gestión con ONOS: el bloqueo automático en el borde. El escenario SDN del que partimos solo tenía la última fila.]
#acc[→ lámina 6]

= 6 · Implementado en GNS3 — Tiaggo (4:30 – 5:10)

#di[Tiaggo][Así se ve en GNS3: 22 nodos y 31 enlaces, en una GNS3 VM con 8 vCPU y 18 GB, en un servidor Proxmox al que entramos por VPN. Todo se construye por scripts contra la API de GNS3, así que es reproducible, y se trabajó por capas: cada capa terminó verificada antes de la siguiente. En ONOS, la aplicación fwd crea un flujo por cada conexión TCP; por defecto crea uno por par de MAC. Ese detalle es lo que hace posible el detector, que explica Juan David.]
#acc[Si falta tiempo, decir solo: «22 nodos, todo por scripts, un flujo por conexión». → lámina 7]

= 7 · El detector: lazo cerrado con ONOS — Juan David (5:10 – 6:30)

#di[Juan David][El detector corre en el NMS y cierra un lazo con el controlador. Cada 5 segundos le pide a ONOS todos los flujos por la API REST. Para cada conexión al puerto 80 se pregunta tres cosas: ¿está viva, creció en los últimos 25 segundos?; ¿es vieja, sigue mandando bytes con más de 20 segundos de edad?; ¿está casi vacía, menos de 50 bytes por segundo y sin respuesta del servidor? Si un mismo origen junta 80 conexiones así, el detector hace un POST a la aplicación ACL de ONOS con la IP y la acción DENY, y ONOS instala el descarte en el switch de borde del atacante.]
#acc[Señalar en el orden en que se dibuja: GET → firma → POST → descarte en acc-N.]
#di[Juan David][La firma junta tres rasgos que un cliente normal no reúne a la vez: muchas conexiones, largas y vacías. El usuario lento tiene conexiones largas, pero pocas y con respuesta. Todo queda registrado en JSON y en Prometheus, y el bloqueo se retira con un solo DELETE.]
#acc[→ lámina 8]

= 8 · E1–E3: impacto y detección — Juan David (6:30 – 7:30)

#di[Juan David][Medimos con experimentos repetibles. El ataque: 400 conexiones, 50 por segundo, una cabecera cada 10 segundos. Sin ataque, los abonados reciben la página en una décima de segundo. Con el ataque y sin defensa, en menos de 20 segundos se ocupan los 150 workers y todas las peticiones caducan a los 10 segundos; el otro servidor, no atacado, sigue bien.]
#di[Juan David][En la gráfica, la línea terracota es el atacante: pasa de 0 a 400 conexiones lentas. La teal es el máximo entre todos los orígenes legítimos: nunca pasa de 34. Lo detectamos a los 30 segundos, y no es casualidad: es la edad mínima, 20 segundos, más la siguiente cabecera, 10 segundos.]
#acc[→ lámina 9]

= 9 · E4 / E4b: bloqueo y recuperación — Juan David (7:30 – 8:20)

#di[Juan David][En modo bloquear, el detector cortó el ataque a los 29,5 segundos, sin bloquear a ningún legítimo. Pero miren abajo: el servicio no vuelve al instante; las conexiones bajan por escalones de unas 150. ¿Por qué? Las que no caben en los 150 workers esperan en la cola del sistema operativo. Tras el bloqueo el atacante ya no manda nada, pero Apache no lo sabe: cada tanda tarda un Timeout en caducar.]
#di[Juan David][Lo modelamos: techo de 400 entre 150, por el Timeout. Con 60 segundos, 180; medimos unos 200. Con 20 segundos, 60; medimos unos 92. Y con Timeout 20, la mediana del tiempo de respuesta durante el ataque bajó de 10 segundos a 0,11. Conclusión: la red corta el ataque, el servidor fija la recuperación. Las dos defensas se complementan.]
#acc[→ lámina 10]

= 10 · Lo que ve el abonado — Juan David (8:20 – 8:40)

#di[Juan David][Esto es lo que vive el abonado. Sin defensa, la petición caduca a los 10 segundos durante todo el ataque. Con el detector y Timeout 20, vuelve a décimas de segundo: la mediana de los abonados durante el ataque bajó de 10 segundos a 0,11. Y ningún legítimo fue bloqueado, tampoco el usuario lento.]
#acc[Si falta tiempo, decir solo: «de 10 segundos a 0,11». → lámina 11]

= 11 · E5: umbrales y falsos positivos — Juan David (8:40 – 9:30)

#di[Juan David][¿Por qué 80? Repetir el ataque para cada combinación habría tomado horas, así que grabamos los 91 ciclos de flujos de E2 y los pasamos por la misma función del detector con 45 combinaciones. Hallazgo: bajo ataque, los legítimos también parecen lentos, porque reintentan cerrar; la sonda del NMS llegó a 34, muy cerca del umbral inicial de 40. Con N 80, D 20 y T 5 detectamos igual de rápido, sin falsos positivos y con un margen de 80 sobre 34, unas 2,3 veces. Si el sondeo se espacia a 30 segundos, el máximo legítimo sube a 103: el detector se confunde. Y el usuario lento nunca pasó de 7. Ahora, el núcleo que une todo esto.]
#acc[→ lámina 12]

= 12 · Núcleo MPLS con TE — Juan David (9:30 – 10:30)

#di[Juan David][El núcleo es el anillo de la Tarea 04 con roles de operador: PE-Norte, P1, PE-DC y PE-Sur, con OSPF y MPLS con LDP. Para que la ingeniería de tráfico tenga sentido forzamos un conflicto: con estos costos, el camino por PE-Sur suma 10 y el camino por P1 suma 20, así que el IGP manda todo por PE-Sur, y ahí limitamos un tramo a 2 megabits con shaping.]
#acc[Señalar primero el camino terracota (IGP) y luego el teal (túnel).]
#di[Juan David][El video, de 1 megabit, no sigue al IGP: va por túneles RSVP-TE con ruta explícita por P1 y 1,5 megabits reservados en cada salto, con una opción dinámica de respaldo. Solo el video entra al túnel, por una ruta estática /32.]
#acc[→ lámina 13]

= 13 · T1 / T2: el video bajo congestión — Juan David (10:30 – 11:20)

#di[Juan David][Primero comprobamos que el emulador no era el cuello: por P1 pasan 4 megabits sin pérdida y el tramo estrecho entrega 1,96. Luego, con el video corriendo, otro usuario manda 3 megabits UDP por el mismo tramo. Sin túnel, T1, el video perdió 50, 49 y 45 %: 48,1 % de media. Con túnel, T2, 0 % en las tres corridas. Y la carga también mejoró, de 1,5 a 1,9 megabits, porque ya no compartía el tramo con el video. La ingeniería de tráfico protege al tráfico elegido y además usa mejor la red.]
#acc[→ lámina 14]

= 14 · S1 y gestión SNMPv3 — Juan David (11:20 – 12:15)

#di[Juan David][Después probamos una falla: con el video en curso apagamos el primer enlace del túnel. El router mandó al NMS un trap SNMPv3 linkDown, cifrado, por la red de gestión, y el túnel pasó solo a su opción dinámica. El video perdió 44 paquetes de 5180, 0,85 %, todos en el mismo segundo: un corte de medio segundo. Al restaurar, el túnel volvió por P1.]
#di[Juan David][Todos los equipos se gestionan solo por su interfaz de gestión con SNMPv3 authPriv, SHA y AES-128, una ACL que solo deja entrar al NMS y un engineID fijo para poder descifrar los traps. Los cinco equipos están en up en Prometheus. Tiaggo sigue con la zona Sur.]
#acc[→ lámina 15]

= 15 · Auditoría L2: antes y después — Tiaggo (12:15 – 13:15)

#di[Tiaggo][La zona Sur la trabajamos como una auditoría: atacamos el switch con su configuración de fábrica, aplicamos los controles y repetimos exactamente los mismos ataques, con un script que guarda la evidencia del switch, de la víctima y del gateway. ARP spoofing: de fábrica la víctima y el gateway quedaron envenenados; con DAI se descartaron las 20 respuestas falsas. BPDU con prioridad 0: el atacante se volvía raíz; con BPDU Guard el puerto se apaga, llega un trap al NMS y vuelve solo a los 30 segundos. LLDP falso: desaparece. MAC flooding: la tabla pasaba de 14 a 3014 entradas; con port-security no cambia y cuenta 3000 violaciones. Cinco de cinco vulnerables; cinco de cinco frenados, también después de reiniciar el switch.]
#acc[→ lámina 16]

= 16 · El hallazgo A0 — Tiaggo (13:15 – 14:00)

#di[Tiaggo][El hallazgo más grave no estaba en el plan. De fábrica, todos los puertos del switch estaban en la VLAN 1, incluido el que va al switch de gestión. La LAN de abonados y el plano de gestión eran un solo dominio de difusión. Bastó con que el atacante se pusiera una IP de gestión para llegar por Capa 2 a la API de ONOS: HTTP 200, sin pasar por ningún router ni por la ACL. Eso es entregar el controlador de toda la red SDN. Separar la gestión en la VLAN 99 lo cerró: HTTP 000.]
#acc[→ lámina 17]

= 17 · Límites y trabajo futuro — Tiaggo (14:00 – 14:40)

#di[Tiaggo][Somos claros con los límites. El detector trabaja por IP de origen: un ataque distribuido, con cada origen por debajo de 80, no lo activaría. Calibramos con un solo perfil de ataque; Slow POST y Slow Read tienen otra firma. Y la red está emulada. Como trabajo futuro: agregar por servidor de destino para ataques distribuidos, comparar con un IDS clásico como Suricata, probar la defensa durante una falla del núcleo y evaluar mod_reqtimeout. Juan David abre las conclusiones.]
#acc[→ lámina 18]

= 18 · Conclusiones — Juan David → Tiaggo (14:40 – 15:40)

#di[Juan David][Primero: un Slowloris de 33 kilobits tumba un Apache de fábrica y el monitoreo por caudal no lo ve; hay que mirar conexiones, no volumen. Las estadísticas de flujo de ONOS bastan: bloqueo a los 29,5 segundos, sin falsos positivos, con margen de 2,3. Y la recuperación la fija el servidor.]
#di[Juan David][Segundo: RSVP-TE protegió al video, de 48,1 a 0 % de pérdida, y ante una falla el corte fue de medio segundo, avisado por un trap SNMPv3 cifrado.]
#di[Tiaggo][Tercero: un switch de fábrica cayó ante los cinco ataques, y el peor exponía al controlador SDN. Con los controles, los cinco quedaron frenados. Ahora Gerson nos muestra la red funcionando en vivo.]
#acc[→ lámina 19 un par de segundos; Gerson pasa a la terminal (Alt+Tab).]

= 19 · LABORATORIO EN VIVO · Capa 1 — Gerson (15:40 – ≈ 25:30)

*Mecánica:* Gerson se queda en la laptop, teclea todo (↑ + *Enter*) y narra todo el laboratorio de la Capa 1. D1–D6 es el esqueleto; lo amplía con `demo_tecnica` T1–T9 (topología, OVS/ONOS, Apache, scripts, Wireshark, logs). Juan David y Tiaggo retoman en D7 y D8 si alcanza el tiempo. Si algo no sale en 15 s, Gerson pasa al plan B; *nadie depura delante del profe*.

== D1 · Red normal · Gerson
#di[Gerson][Esta es la red corriendo ahora: 22 nodos en verde. Un abonado del Norte pide la página a web-1.]
#cmd("en usu-N1 curl -s -m 10 -o /dev/null -w \"HTTP %{http_code} en %{time_total} s\\n\" http://172.20.100.10/")
#sal("HTTP 200 en 0.1xx s        (≈ 0,1 s, como en E1)")
#di[Gerson][Responde en una décima. En Grafana: pocos workers ocupados y el tiempo de respuesta abajo.]
#acc[Alt+Tab a Grafana, fila «Servicio web». Luego volver a la terminal.]

== D2 · El ataque · Gerson
#cmd("en atk-N sh -c \"mkdir -p /root/ataques; DURACION=240 setsid ataque > /root/ataques/demo.log 2>&1 &\"")
#sal("(no imprime nada: el ataque corre en segundo plano 240 s)")
#di[Gerson][Desde atk-N lanzamos el Slowloris contra web-1: 400 conexiones, 50 por segundo, una cabecera cada 10 segundos, durante 4 minutos. Es el mismo ataque de los experimentos. Gasta unos 33 kilobits.]
#acc[Alt+Tab a Grafana.]

== D3 · La caída en Grafana · Gerson
#di[Gerson][Miren la fila del servicio web: los workers de web-1 suben a 150, el máximo, y el tiempo de respuesta de todos los abonados salta a 10 segundos. web-2, que no es atacado, sigue bien.]
#acc[Volver a la terminal.]
#cmd("en usu-N1 curl -s -m 10 -o /dev/null -w \"HTTP %{http_code} en %{time_total} s\\n\" http://172.20.100.10/")
#sal("HTTP 000 en 10.0xx s       (caduca: no hay worker libre)")
#di[Gerson][El abonado ya no es atendido: caduca a los 10 segundos.]
#ojo[si Grafana tarda en refrescar, decir «Prometheus consulta cada pocos segundos» y señala el `curl`, que ya muestra el fallo.]

== D4 · Bloqueo automático · Gerson
#di[Gerson][Nadie ha tocado nada. A los 30 segundos más o menos, el detector debió decidir.]
#cmd("nms \"sudo grep bloqueo /var/log/detector/eventos.jsonl | tail -n 1\"")
#sal("{\"t\": ..., \"hora\": \"..\", \"evento\": \"bloqueo\", \"origen\": \"172.20.1.66\",
 \"lentos\": 3xx, \"vivos\": 4xx, \"http\": 201}")
#cmd("nms \"curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/acl/rules\"")
#sal("{\"aclRules\":[{\"id\":\"...\",\"srcIp\":\"172.20.1.66/32\", ... \"action\":\"DENY\"}]}")
#di[Gerson][Detectó al atacante con más de 300 conexiones lentas y le pidió a ONOS la regla de descarte, que ya está instalada en acc-N, el switch de borde. En Grafana, la fila del detector: la curva del atacante cruza el umbral de 80 y el panel de bloqueos se pone en 1.]
#ojo[si a los 60 s no hay bloqueo: `nms "systemctl is-active detector"`; si está caído, `nms "sudo systemctl restart detector"` y decir «necesita unos ciclos de historial». Si no, plan B.]

== D5 · Recuperación · Gerson
#di[Gerson][Ahora vemos lo que explicamos en E4: las conexiones de web-1 bajan por escalones de unas 150, porque Apache espera un Timeout por cada tanda. Con Timeout 20, unos 92 segundos en el experimento. Durante la espera, el atacante sigue intentando, pero sus paquetes mueren en el borde, antes del núcleo.]
#acc[Cuando el tiempo de respuesta en Grafana vuelve abajo, repetir el `curl`.]
#cmd("en usu-N1 curl -s -m 10 -o /dev/null -w \"HTTP %{http_code} en %{time_total} s\\n\" http://172.20.100.10/")
#sal("HTTP 200 en 0.1xx s")
#di[Gerson][Servicio normal, sin que nadie interviniera.]

== D6 · Dejar limpio · Gerson
#cmd("en atk-N pkill slowhttptest")
#cmd("nms \"curl -s -u onos:rocks -X DELETE http://132.1.2.1:8181/onos/v1/acl/rules\"")
#di[Gerson][Paramos el ataque y retiramos el bloqueo con un solo DELETE.]
#acc[Si queda tiempo: «Juan David les muestra el núcleo» → D7. Si no: «Volvemos a la presentación» → Alt+Tab al deck, lámina 20.]

== D7 · (Si alcanza) Capa 2: video por el túnel RSVP-TE · Juan David narra (≈ 2:00)
#acc[Gerson teclea; Juan David señala. Antes: _Start capture_ en PE-Norte ↔ P1. Detalle: `demo_tecnica` T10 (sin S1).]
#cmd("consola 5006 'enable' 'terminal length 0' 'show mpls traffic-eng tunnels brief | include VIDEO' 'show ip route 172.20.100.20' 'show mpls traffic-eng tunnels Tunnel0 | include State:|Explicit Route|OutLabel' 'show ip rsvp reservation' --espera 2")
#sal("* directly connected, via Tunnel0
State: explicit path option 1 is active
OutLabel : GigabitEthernet1/0, 17
... SE LOAD 1500K")
#cmd("en srv-video tail -3 /var/log/iperf3.log")
#sal("... 1.01 Mbits/sec  2.584 ms  0/87 (0%)")
#di[Juan David][vid-N manda un video de 1 megabit a srv-video todo el tiempo. La ruta /32 del servidor de video sale por el Tunnel0, con la ruta explícita por P1, la etiqueta que muestre OutLabel (hoy 16) y 1,5 megabits reservados. En srv-video llega 1 megabit con 0 % de pérdida. En Wireshark, el video viaja con esa misma etiqueta MPLS y RSVP refresca la reserva con PATH y RESV. Es lo que en T2 nos dio 0 % de pérdida bajo congestión.]

== D8 · (Si alcanza) Capa 3: ataques L2 contra sw-Sur · Tiaggo narra (≈ 2:00)
#acc[Gerson teclea; Tiaggo señala. Antes: _Start capture_ en sw-Sur ↔ atk-L2. Detalle: `demo_tecnica` T11.]
#cmd("en atk-L2 ataque-l2 arp --segundos 12
consola 5030 'enable' 'terminal length 0' 'show ip arp inspection statistics vlan 10' 'show logging | include SW_DAI' --espera 2")
#sal("10     72     24     0     24      (24 ACL Drops: respuestas falsas descartadas)")
#cmd("en atk-L2 ataque-l2 macflood --tramas 1000
consola 5030 'enable' 'terminal length 0' 'show port-security interface Gi0/3' --espera 2")
#sal("Port Status : Secure-up · Violation Mode : Restrict · Security Violation Count : 1000")
#cmd("en atk-L2 sh -c 'ip addr add 132.1.2.250/24 dev eth0; curl -s -m 6 -o /dev/null -w \"API ONOS: HTTP %{http_code}\\n\" -u onos:rocks http://132.1.2.1:8181/onos/v1/devices; ip addr del 132.1.2.250/24 dev eth0'")
#sal("API ONOS: HTTP 000")
#di[Tiaggo][La zona Sur no es SDN: la defiende el propio switch. ARP spoofing: DAI descarta todas las respuestas falsas y la víctima sigue viendo la MAC real del gateway. MAC flooding: mil violaciones y ninguna MAC nueva en la tabla; el puerto sigue arriba. Y el hallazgo A0: el atacante se pone una IP de gestión e intenta llegar a la API de ONOS: HTTP 000, ya no llega. Volvemos a la presentación.]
#acc[Alt+Tab al deck → lámina 20.]

= 20 · Cierre — Gerson (al terminar la demo)

#di[Gerson][En resumen: una red de operador que, ante un ataque que el monitoreo por caudal no ve, lo detecta y lo bloquea sola desde el controlador SDN. Muchas gracias, ingeniero; quedamos atentos a sus preguntas.]

= D · Tarjeta de demo (copiar al grupo)

#text(size: 7.2pt)[#table(columns: (auto, auto, 1fr), inset: (x: 2.5pt, y: 2pt), stroke: 0.4pt + luma(140),
  fill: (_, r) => if r == 0 { luma(220) },
  [*Paso*], [*Narra*], [*Teclea Gerson → debe aparecer*],
  [D1], [Gerson], [`en usu-N1 curl … http://172.20.100.10/` → *HTTP 200* en ≈ 0,1 s],
  [D2], [Gerson], [`en atk-N sh -c "… ataque …"` → nada (corre de fondo 240 s)],
  [D3], [Gerson], [Grafana: workers 150, respuesta 10 s · `curl` → *HTTP 000* en 10 s],
  [D4], [Gerson], [`grep bloqueo …eventos.jsonl` → origen 172.20.1.66 · `acl/rules` → *DENY*],
  [D5], [Gerson], [Grafana: escalones (≈ 92 s) · `curl` → *HTTP 200*],
  [D6], [Gerson], [`pkill slowhttptest` · `DELETE …/acl/rules`],
  [D7 (si alcanza)], [Juan David], [Consola de PE-Norte: `show … Tunnel0` → *Tunnel0, etiqueta de OutLabel (hoy 16), 1500K* · `iperf3.log` → *0 %*],
  [D8 (si alcanza)], [Tiaggo], [`ataque-l2 arp` → *24 ACL Drops* · `macflood` → *1000 violaciones* · A0 → *HTTP 000*],
)]

= E · Plan B

- *No hay VPN / la VM no responde:* Gerson: «Tenemos la misma prueba grabada» → video de la demo. Sin video: tecla *Fin* → lámina 21 (anexo: Grafana durante E2/E4/E4b) y narrar D1–D5 sobre ella; luego las gráficas de las láminas 8, 9 y 10. D7 y D8 se omiten.
- *El ataque no tumba web-1:* `en atk-N cat /root/ataques/demo.log`; si `slowhttptest` no arrancó, relanzar D2 una vez.
- *Un nodo Docker sin interfaces:* Stop/Start en GNS3 y repetir el paso.
- *Grafana sin datos:* seguir con los `curl` y el `grep` del detector; la evidencia está en la terminal.

= F · Preguntas probables

#pr[¿Por qué no basta un umbral de caudal?][Tiaggo][El ataque usó 33 kbit/s, casi 8 veces menos que el enlace de 256 kbit/s del usuario lento. Por volumen es un abonado más; por conexiones es evidente: más de 330 lentas frente a 34.]

#pr[¿Por qué tarda 30 s? ¿Se puede bajar?][Juan David][Es la edad mínima D más el intervalo de cabeceras: 20 + 10. Con D = 10 s y N = 40 el barrido da un falso positivo en el NMS, con 49 conexiones legítimas «lentas». Bajar D cuesta falsos positivos.]

#pr[¿Por qué N = 80 si el ataque tiene 400?][Juan David][Bajo ataque, los legítimos llegan a 34 por los cierres reintentados. 80 deja un margen de 2,3 sin perder velocidad de detección.]

#pr[¿Por qué el servicio no vuelve apenas se bloquea?][Juan David][Hay 400 conexiones para 150 workers; el resto espera en la cola del kernel y cada tanda tarda un Timeout: techo de 400 entre 150, por el Timeout. La red no puede vaciar las colas de Apache.]

#pr[¿Por qué no `mod_reqtimeout`?][Gerson][Usamos Timeout porque permite modelar la recuperación con una fórmula simple; mod_reqtimeout queda como trabajo futuro. En el caso sin defensa lo desactivamos, porque Ubuntu lo trae activo.]

#pr[¿Y un ataque distribuido?][Tiaggo][Es el límite principal: el detector agrupa por IP de origen. Trabajo futuro: agregar también por servidor de destino.]

#pr[¿Dónde está el IDS que pide el sílabo?][Gerson][detector.py es un IDS por flujos de OpenFlow, con respuesta automática. Suricata con espejo de puerto queda como trabajo futuro, para compararlos.]

#pr[¿En qué se diferencia de un dashboard de monitoreo?][Gerson][El monitoreo mira; nuestro sistema decide y actúa: detecta y bloquea por la API de ONOS sin intervención humana. Grafana es solo la evidencia.]

#pr[¿Por qué la gestión fuera de banda?][Tiaggo][Para que el ataque o la congestión no corten OpenFlow ni SNMP. Si el canal de control pasara por el plano de datos atacado, el controlador quedaría ciego justo cuando hace falta.]

#pr[¿Cómo distingue al usuario lento?][Tiaggo][Tiene conexiones largas, pero pocas y con respuesta del servidor. Nunca pasó de 7 conexiones lentas.]

#pr[¿Por qué el IGP no va por P1?][Juan David][Por costos: por PE-Sur 5 + 5 = 10, por P1 10 + 10 = 20. OSPF elige el menor; forzamos el conflicto a propósito.]

#pr[¿Por qué mejora también la carga en T2?][Juan David][Porque el video deja de compartir el tramo de 2 Mbit/s: la carga recibida sube de unos 1,5 a unos 1,9 Mbit/s.]

#pr[¿Por qué el engineID fijo?][Juan David][Los traps v3 authPriv se descifran con claves ligadas al engineID del emisor; si cambia, el NMS no puede descifrarlos.]

#pr[En S1, ¿cuánto tardó el túnel en cambiar?][Juan David][El corte que sufrió el video fue de medio segundo: 44 paquetes de 5180, todos en el mismo segundo. Los 8,1 s de la captura 59 son lo que tarda el script en _ver_ el cambio por consola (sondeo), no el corte.]

#pr[¿Por qué A0 es el más grave?][Tiaggo][Porque entrega el controlador de toda la red SDN: con la API de ONOS se puede reprogramar cualquier switch. Y saltaba la ACL de los routers porque iba por Capa 2.]

#pr[¿Por qué _restrict_ y no _shutdown_ en port-security?][Tiaggo][Para no dejar sin servicio al abonado legítimo: descarta y cuenta las tramas con otra MAC sin apagar el puerto.]

#pr[¿Es reproducible?][Tiaggo][Sí: todo se construye por scripts contra la API de GNS3, por capas, y probamos un ciclo completo de apagado y reinicio.]

= G · Después

Gerson: `python gns3/build_project.py apagar` (verifica startup = running, apaga el NMS y cierra el proyecto) y luego apagar la VM. Nada de snapshots de GNS3.
