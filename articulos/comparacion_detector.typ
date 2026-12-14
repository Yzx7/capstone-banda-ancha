// Versión PDF de comparacion_detector.md (mismo contenido, sin resumir).
#set document(title: "El detector de Slowloris frente a los artículos")
#set page(paper: "a4", margin: (x: 1.3cm, y: 1.1cm),
  footer: context [#set text(6.5pt); Detector de Slowloris frente a los artículos · Redes de Banda Ancha · Capstone #h(1fr) #counter(page).display("1 / 1", both: true)])

#set text(font: ("Calibri", "Segoe UI"), size: 9.2pt, lang: "es", hyphenate: true)
#set par(justify: true, leading: 0.48em, spacing: 0.55em)
#show raw: set text(font: "Consolas", size: 7.4pt)
#show table: set par(justify: false)
#set table(inset: (x: 3pt, y: 2pt), stroke: 0.4pt + luma(140), fill: (_, r) => if r == 0 { luma(220) })
#set heading(numbering: none)
#show heading: set text(fill: black)
#show heading.where(level: 1): it => block(above: 0.7em, below: 0.35em, width: 100%,
  fill: luma(225), inset: (x: 3pt, y: 2.5pt), text(size: 9.4pt, weight: "bold", it.body))
#show heading.where(level: 2): it => block(above: 0.6em, below: 0.3em, text(size: 9.6pt, weight: "bold", it.body))
#set list(spacing: 0.4em, indent: 0.2em, body-indent: 0.4em)
#set enum(spacing: 0.4em, indent: 0.2em, body-indent: 0.4em)

#block(below: 0.6em)[
  #align(center)[#text(size: 12.5pt, weight: "bold")[El detector de Slowloris frente a los artículos]]
  #v(-0.2em)
  #align(center)[#text(size: 7.8pt)[Comparación del detector del Capstone (#raw("nms/detector/detector.py")) con los artículos leídos (#raw("INVESTIGACION.md"), guiones B1–B3). Redactado el 2026-12-11.]]
]

= 1. Cómo funciona el nuestro

Cada T = 5 s el detector consulta #raw("GET /onos/v1/flows"). Como #raw("fwd") crea un flujo por conexión TCP, cada conexión trae sus propios contadores (#raw("life"), #raw("bytes")). Una conexión se marca *lenta* cuando cumple tres condiciones a la vez:

#table(columns: (1.3fr, 0.9fr, 1.4fr),
  [*Condición*], [*Umbral*], [*Qué significa*],
  [Sigue enviando bytes y ya tiene más de D s], [D = 20 s], [Sigue viva después de mucho tiempo],
  [Tasa media baja], [menos de R = 50 B/s], [Casi no envía datos],
  [Respuesta casi vacía], [menos de RESP = 2000 B], [El servidor nunca respondió, porque la petición no termina],
)

Si una misma IP de origen tiene *N = 80 o más conexiones lentas*, el detector hace #raw("POST /onos/v1/acl/rules") con #raw("DENY") y ONOS bloquea esa IP en su switch de borde. En la prueba bloqueó al atacante a los *29,5 s*, sin falsos positivos y con un margen de 2,3 veces sobre el peor caso legítimo (más de 330 conexiones lentas del atacante frente a 34 como máximo de un origen legítimo y 7 del usuario lento).

= 2. Qué tomamos de cada artículo

#table(columns: (0.7fr, 1.5fr, 1.5fr),
  [*Artículo*], [*Qué tomamos*], [*En qué nos diferenciamos*],
  [*\[1\] Rahman 2026* (XGBoost con datos de flujo, CIC-DDoS2019)],
  [*La firma*: se detecta por características de flujo (duración larga, tasa bajísima, mucho tiempo sin actividad) y no por volumen. Nuestras condiciones D y R son esa misma idea, medida con los contadores de ONOS.],
  [Ellos entrenan un modelo con un dataset público (99,98 %, posiblemente inflado). Nosotros usamos umbrales explicables, en vivo y sin entrenamiento.],
  [*\[5\] Reed 2025* (J48 con 2 atributos, IoT)],
  [1) Se puede detectar con *pocos atributos y poco costo*: nosotros no capturamos paquetes, solo leemos contadores. 2) *Los clientes lentos legítimos*: de aquí salió el experimento E5 con #raw("lento-S"). 3) El mismo banco: Apache con #raw("MaxRequestWorkers = 150").],
  [Ellos miden longitud de paquete y tiempo entre paquetes, así que necesitan capturar. Nosotros separamos al cliente lento legítimo con la condición de *respuesta*: él sí recibe datos y el atacante no.],
  [*B1 Pérez-Díaz 2020* (ONOS + IDS con ML + IPS)],
  [La *arquitectura*: el detector corre fuera del controlador y bloquea con reglas de ONOS.],
  [Ellos usan un MLP (95 %) y una mitigación gradual por probabilidad (10 % → 100 %). Nosotros bloqueamos de una vez al pasar el umbral. Ellos no reportan tiempos de detección ni de bloqueo; nosotros sí.],
  [*B2 Lukaseder 2018* (Ryu + Bro, mitigación desde la red)],
  [La idea de *mitigar desde la red sin tocar el servidor* (detector externo → controlador → descarte).],
  [Ellos copian el tráfico hacia Bro y deciden por cliente (tasa y regularidad de los paquetes). Además envían *RST al servidor* para liberar sus procesos, algo que nosotros no hacemos. Ellos evalúan sobre trazas grabadas y detectan Slowloris en 211 s de media.],
  [*B3 John 2022* (SDMM en Ryu)],
  [También lee *contadores de bytes del switch*, sin capturar paquetes. Es el más parecido en la señal que usa.],
  [Ellos buscan ráfagas de tamaño repetido por cliente y tardan de 240 a 280 s. Nosotros contamos conexiones lentas por origen y tardamos 29,5 s. Ellos sí detectan *Slowloris por HTTP/2*; nosotros no.],
)

= 3. Lo que aportamos nosotros

- *Medimos en vivo de punta a punta*: el tiempo hasta el bloqueo, los falsos positivos y la recuperación del servidor. Ninguno de los artículos mide las tres cosas juntas.
- *El tiempo de recuperación depende del servidor, no de la red*: ⌈conexiones / workers⌉ × #raw("Timeout"). Bloquear en la red frena el ataque, pero no libera las conexiones que ya estaban abiertas.
- *Métricas en Prometheus y Grafana como parte del método*, y una *red híbrida MPLS + SDN*. No encontramos artículos con ninguna de las dos cosas.

= 4. Puntos débiles frente a los artículos

+ *Ataque distribuido o de una sola conexión.* El ataque de B2 abre una conexión por IP y el de B3 (HTTP/2) mete todo en una sola conexión TCP. Ninguno llega a N = 80, así que nuestro detector no los vería. B1, B2 y B3 deciden por cliente o por flujo.
+ *Un solo tipo de ataque calibrado.* Solo probamos #raw("slowhttptest -H"). Reed también cubre Slow POST y Slow Read, que tienen otra firma.
+ *No liberamos el servidor.* El RST de B2 evitaría esperar el #raw("Timeout") de Apache.

Las ideas que valdría la pena tomar como trabajo futuro son el RST al servidor (B2), la mitigación gradual (B1) y una métrica de bytes por flujo para cubrir HTTP/2 (B3).

= 5. Los artículos del profesor y el aprendizaje automático

El profesor mandó cuatro artículos (#raw("books/19_11_2026/")). *Dos detectan con aprendizaje automático*: \[1\] con XGBoost y \[5\] con un árbol J48. Los otros dos no tratan de detección: \[11\] es una arquitectura SDN con QoS y \[16\] es un tutorial de Mininet + ONOS.

#table(columns: (0.7fr, 1.2fr, 1.4fr, 1.6fr),
  [*Artículo*], [*Modelo*], [*Atributos que usa*], [*Resultado que reporta*],
  [*\[1\] Rahman 2026*], [XGBoost: 300 árboles, profundidad 6, validación cruzada de 10 particiones], [De flujo: duración, IAT, paquetes/s, bytes/s, ida/vuelta, tiempo ocioso], [99,98 % de exactitud sobre CIC-DDoS2019. Lo más importante: IAT, tasa de paquetes y tiempo ocioso],
  [*\[5\] Reed 2025*], [Árbol J48 (Weka)], [Solo 2: longitud del paquete #raw("lp") y tiempo entre paquetes #raw("Δt")], [96,2 %, que baja a 95,9 % al agregar clientes lentos legítimos. Captura 99,2 % menos paquetes],
)

== 5.1 Qué rescatamos del aprendizaje automático sin usar un modelo

Los atributos que más pesaron en esos modelos son los mismos que medimos con los contadores de ONOS. Cada condición del detector traduce uno de ellos:

#table(columns: (1fr, 1.6fr),
  [*Atributo de los modelos*], [*Nuestro equivalente con contadores de ONOS*],
  [Duración del flujo y tiempo ocioso (\[1\])], [#raw("edad_cambio ≥ D") (sigue enviando con más de 20 s) y la ventana #raw("VIVO") (lleva menos de 25 s sin crecer)],
  [Paquetes/s y bytes/s (\[1\]); #raw("lp") y #raw("Δt") (\[5\])], [#raw("bytes / life < R") (menos de 50 B/s de media)],
  [Atributos de vuelta (_backward_) (\[1\])], [#raw("vuelta < RESP") (el servidor devolvió menos de 2000 B)],
)

Hay además un parecido de fondo: el J48 de \[5\] es un *árbol de decisión*, y nuestra regla funciona como un árbol hecho a mano, con tres cortes por conexión y un conteo por origen. La diferencia es que nuestros cortes los fijamos y justificamos nosotros (con E1 y el barrido de E5), mientras que el árbol de \[5\] los aprende de los datos.

De \[5\] tomamos también su advertencia: los datasets públicos no traen *ataques sigilosos* ni *clientes lentos legítimos*, y por eso las exactitudes cercanas al 100 % pueden estar infladas. Esa advertencia es la que motivó el experimento E5.

== 5.2 Por qué no usamos un modelo de aprendizaje automático

+ *No tenemos datos etiquetados propios.* Solo hay un perfil de ataque (#raw("slowhttptest -H")) y unos pocos clientes. Con eso un modelo memorizaría el banco y no aprendería el ataque.
+ *Un modelo entrenado con CIC-DDoS2019 no se puede usar tal cual.* Sus atributos (IAT por paquete, tiempo ocioso) salen de capturar paquetes. ONOS solo entrega #raw("life") y #raw("bytes") acumulados de cada flujo, así que habría que reentrenar con nuestros propios atributos.
+ *Un umbral se explica número por número.* Ante el profesor se puede justificar por qué N = 80, D = 20 s y R = 50 B/s. La exactitud de un modelo engaña cuando las clases están desbalanceadas, como se vio en B1.
+ *Los números no son comparables.* \[1\] y \[5\] miden la clasificación sobre un dataset. Nosotros medimos en vivo el tiempo hasta el bloqueo (29,5 s) y los falsos positivos (0).

== 5.3 Cómo se podría agregar como trabajo futuro

El detector ya graba cada ciclo de flujos (#raw("GRABAR=/var/log/detector/flujos.jsonl")), y #raw("nms/experimentos/replay.py") vuelve a ejecutar #raw("evaluar()") sobre esos datos. Esas mismas grabaciones podrían servir para *entrenar un árbol de decisión al estilo de \[5\]* con los atributos que da ONOS (edad, tasa, bytes de vuelta) y compararlo con el umbral. Para que valga la pena hacen falta más perfiles de ataque (Slow POST, Slow Read, ataques repartidos entre varias IP) y más clientes lentos.

== 5.4 Los otros dos artículos del profesor

- *\[11\] Ascencio Villagra 2026* usa el mismo método de laboratorio que nosotros: GNS3 + Docker + Open vSwitch + un controlador (OpenDaylight) + reglas por la API _northbound_. Su idea de proteger el tráfico crítico con QoS es la misma de la ingeniería de tráfico RSVP-TE que protegió al video. Su lección: «SDN sola no garantiza nada sin una política de QoS».
- *\[16\] Alotaibi 2025* respalda el uso de ONOS y explica por qué sin la aplicación #raw("fwd") no hay ping. Para nosotros #raw("fwd") es además lo que crea un flujo por conexión, y sin eso el detector no tendría contadores por conexión.

= 6. Respuesta corta para la exposición

*La firma viene de Rahman y Reed, la arquitectura de B1 y B2, y la señal (leer contadores sin capturar) de B3. Nuestro aporte es el umbral explicable, la medición en vivo y el uso de la respuesta del servidor para no bloquear al cliente lento legítimo.*

Si preguntan *«¿por qué no usaron IA?»*: los dos artículos del profesor que usan aprendizaje automático (XGBoost en \[1\] y J48 en \[5\]) nos dijeron *qué atributos mirar*, y nuestras tres condiciones son esos mismos atributos medidos con los contadores de ONOS. No entrenamos un modelo porque no teníamos datos etiquetados propios y porque un umbral se explica y se calibra en vivo. Ya grabamos los flujos, así que entrenar un árbol como el de \[5\] queda como trabajo futuro.
