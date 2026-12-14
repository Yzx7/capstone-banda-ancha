// Generado por build_guiones.py a partir de guion.md. No editar a mano.
#set document(title: "Guion — B1 en profundidad (≈ 20 min + preguntas)")
#set page(paper: "a4", margin: (x: 0.75cm, y: 0.7cm), columns: 2,
  footer: context [#set text(6.5pt); Guion · Explicación en profundidad del artículo B1 · Redes de Banda Ancha · Capstone #h(1fr) #counter(page).display("1 / 1", both: true)])
#set columns(gutter: 0.55cm)
#set text(font: ("Calibri", "Segoe UI"), size: 8.2pt, lang: "es", hyphenate: true)
#set par(justify: true, leading: 0.48em, spacing: 0.55em)
#show raw: set text(font: "Consolas", size: 7.4pt)
#show table: set par(justify: false)
#set heading(numbering: none)
#show heading: set text(fill: black)
#show heading.where(level: 1): it => block(above: 0.7em, below: 0.35em, width: 100%,
  fill: luma(225), inset: (x: 3pt, y: 2.5pt), text(size: 9.4pt, weight: "bold", it.body))
#show heading.where(level: 2): it => block(above: 0.6em, below: 0.3em, text(size: 8.9pt, weight: "bold", it.body))
#set list(spacing: 0.4em, indent: 0.2em, body-indent: 0.4em)

#place(top, scope: "parent", float: true, clearance: 0.4em)[
  #align(center)[#text(size: 12.5pt, weight: "bold")[Guion — B1 en profundidad (≈ 20 min \+ preguntas)]]
  #v(-0.2em)
  #text(size: 7.8pt)[Deck: *#raw("/presentations/sdn-lrddos-ml") en Sup\-rYuriNotes* (23 láminas; ← → o espacio; #raw("N") muestra las notas del ponente, #raw("O") el índice). Reemplazó al resumen de 12 láminas del 2026\-12\-03 (sigue en el historial de git). Datos: solo los de #raw("resumen.md"). Páginas \= las de la revista. *Pedido del profesor:* «exposición de explicación profunda». Por eso, además de resumir, se explica *cómo funciona cada pieza* (ataque, arquitectura, algoritmos, modelos, métricas) y se *verifican los números* del artículo. *Hilo conductor (decirlo al inicio y al final):* _la arquitectura es buena idea; la evidencia del 95 % es más débil de lo que parece._ Si falta tiempo, recortar en este orden: lámina 6 (trabajos previos) → 13 (modelos) → 7 (SDN). Nunca recortar 9, 11, 16 y 17: son la «explicación profunda».]
  #table(columns: (auto, 1fr, auto) * 2, inset: (x: 3pt, y: 1.6pt), stroke: 0.4pt + luma(140),
    fill: (_, r) => if r == 0 { luma(220) },
    [*\#*], [*Lámina*], [*Tiempo*], [*\#*], [*Lámina*], [*Tiempo*],
    [1], [Portada], [0:00–0:30], [13], [Seis modelos], [12:00–12:45],
    [2], [Pregunta y ruta], [0:30–1:00], [14], [Métricas], [12:45–13:45],
    [3], [Modelo del LR\-DDoS], [1:00–2:15], [15], [Resultados], [13:45–14:45],
    [4], [En HTTP: el pool de hilos], [2:15–3:30], [16], [La vara del 85,7 %], [14:45–15:20],
    [5], [Por qué es difícil], [3:30–4:30], [17], [La tabla 4 no cuadra], [15:20–16:15],
    [6], [Trabajos previos], [4:30–5:30], [18], [El banco y lo que no midieron], [16:15–17:00],
    [7], [SDN en 3 planos], [5:30–6:00], [19], [Límites del diseño], [17:00–17:45],
    [8], [Arquitectura: IPS \+ IDS], [6:00–7:15], [20], [Aportes reales], [17:45–18:30],
    [9], [Vida de un flujo (1–6)], [7:15–8:30], [21], [Relación con el Capstone], [18:30–19:30],
    [10], [Algoritmos 1 y 2], [8:30–9:15], [22], [Conclusión], [19:30–20:00],
    [11], [Mitigación gradual], [9:15–11:00], [23], [Referencia], [—],
    [12], [Dataset CIC DoS 2017], [11:00–12:00], [], [], [],
  )
  #text(size: 7.8pt)[*Cómo leer esto:* lo que va entre «comillas» se dice tal cual; lo demás son indicaciones para el que expone.]
]

= 1 · Portada (0:00–0:30)

«Explico un artículo de IEEE Access de 2020, de investigadores del Tec de Monterrey, la U. de Colima y UT San Antonio. Propone una arquitectura SDN que detecta DDoS de baja tasa con aprendizaje automático y los bloquea desde ONOS. Es el antecedente más cercano a nuestro Capstone.»

= 2 · Pregunta y ruta (0:30–1:00)

«La pregunta del artículo: ¿se puede detectar un ataque que no hace ruido, sin afinar umbrales a mano, y bloquearlo desde el controlador sin cargarlo? Voy en cuatro partes: el ataque, la arquitectura, la evidencia y qué nos deja.» Adelantar el hilo conductor.

= 3 · Modelo del LR\-DDoS (1:00–2:15)

Señalar el dibujo. "Cuatro parámetros: arranca en #raw("s"), manda una ráfaga de ancho #raw("Tb") a tasa #raw("Rb") y la repite cada #raw("Ta"). El truco: entre ráfagas no hay nada, así que la tasa *media* es bajísima y no dispara ningún umbral de volumen." Origen: _shrew attack_ de Kuzmanovic y Knightly — la ráfaga llega justo cuando TCP reintenta tras su RTO, y TCP vuelve a esperar. «Con varias fuentes se intensifica: AFI corre los arranques, AWI pega ráfagas, ARI las suma.»

= 4 · En HTTP: el pool de hilos (2:15–3:30)

«En capa de aplicación es más simple. Slowloris abre conexiones y nunca termina la cabecera: manda una línea cada pocos segundos. Cada conexión ocupa un hilo del servidor. Cuando el pool se llena, el cliente legítimo no entra, aunque la red esté vacía.» Separar: RUDY/SlowBody \= cuerpo lento; Slow Read \= lee lento. «Ojo: HULK, GoldenEye y DDoSSim, que también están en el dataset, son inundaciones HTTP, no de baja tasa. Lo retomo en la evidencia.»

= 5 · Por qué es difícil (3:30–4:30)

Tres razones de Wu: se confunde con fallas de equipo, se esconde entre tráfico legítimo, y casi no se reporta. "Y la razón técnica: casi toda la detección previa usa *umbrales*, y el umbral correcto depende de cada red. Esa es la motivación del ML."

= 6 · Trabajos previos (4:30–5:30)

Recorrer la tabla por familias: entropía, correlación, CPR, variación total → «todas con umbral que hay que afinar». "La más cercana es SHDA de Hong (2018): una app SDN que mira transacciones HTTP incompletas; los autores le critican que el atacante puede cambiar el periodo y burlar los _timeouts_."

= 7 · SDN en 3 planos (5:30–6:00)

Rápido: «Lo que usan de SDN son dos cosas: la app sobre el controlador puede usar cualquier librería, y el controlador puede instalar reglas de descarte en cualquier switch. Lo que temen: el controlador y la TCAM del switch también son blancos.»

= 8 · Arquitectura: IPS \+ IDS (6:00–7:15)

"Dos sistemas separados. El *IPS* vive en ONOS, con tres módulos: gestión de flujos, sospechosos y mitigación. El *IDS* vive en *otro host* —en el banco, un Windows 10— con la API, el selector de modelo y el clasificador. Hablan por JSON. ¿Por qué separarlos? Clasificar es caro; el controlador solo debe decidir reglas. Además el IDS puede estar en cualquier lenguaje y usar GPU."

= 9 · Vida de un flujo (1–6) (7:15–8:30)

Recorrer la animación en orden: (1) regla que atrapa HTTP; (2) el flujo sube por el canal seguro; (3) JSON con las cabeceras y el nombre del modelo; (4) el IDS responde *0 \= legítimo o 1–8 \= tipo de ataque*; (5) lista negra; (6) regla de descarte en el switch. "El paso 2 es el punto débil: *cada* flujo HTTP sube al controlador."

= 10 · Algoritmos 1 y 2 (8:30–9:15)

"El IDS es casi trivial: recibe parámetros, elige modelo, clasifica y responde. Lo interesante es que *la decisión no está aquí*: el IDS solo etiqueta flujos. Quien decide bloquear es el IPS." Mencionar flowtbag: el objeto _flow_ lleva sus 44 atributos.

= 11 · Mitigación gradual (9:15–11:00)

Lámina clave. "Una IP marcada entra con 10 %; cada flujo marcado suma 5 %. Bajo 30 % *no se descarta nada*: si el IDS se equivocó con un legítimo, no le pasa nada. Desde 30 % se descarta al azar en esa proporción —con 60 % caen 6 de cada 10—. Al 100 % se instala la regla por IP de origen y puerto destino, por 7 días.« Cuenta nuestra: »son *19 flujos marcados* para el bloqueo total y los 4 primeros pasan enteros.« Cerrar: »es una histéresis: castiga la reincidencia, no un error aislado."

= 12 · Dataset CIC DoS 2017 (11:00–12:00)

"132 mil flujos; *85,7 % legítimos*: recuerden este número." Quitaron IP, puertos y protocolo —bien hecho: si no, el modelo aprendería _qué IP ataca_, no _cómo ataca_—. El dataset era de paquetes y lo convirtieron a flujos con flowtbag.

= 13 · Seis modelos (12:00–12:45)

Árboles (J48, Random Tree, REPTree): reglas de corte; Random Forest: 50 árboles que votan; SVM: frontera con kernel RBF (87 % frente a 83–86 % de los otros kernels); MLP: 3 capas ocultas, 30 épocas. Afinados con búsqueda aleatoria y en rejilla.

= 14 · Métricas (12:45–13:45)

Explicar la matriz de confusión con «ataque \= positivo». "Exactitud mira todo; *recall* \= de los ataques reales, cuántos atrapé; *FAR* \= de los legítimos, a cuántos acusé.« Señalar el error del texto: »definen FN y FP al revés de sus propias fórmulas; usamos las fórmulas."

= 15 · Resultados (13:45–14:45)

"MLP gana: 95,01 % de exactitud, 0,52 % de falsas alarmas, recall 0,945. SVM segundo. Pero miren los árboles: 90 % de exactitud y recall de 0,5: *dejan pasar la mitad de los ataques*."

= 16 · La vara del 85,7 % (14:45–15:20)

«Si 85,7 % es legítimo, un detector que dice siempre 'legítimo' saca 85,7 % sin detectar nada. Esa es la vara real: el MLP mejora de 85,7 a 95, no de 0 a 95. Los árboles pasan del 90 % con recall de 0,5.»

= 17 · La tabla 4 no cuadra (15:20–16:15)

"Hicimos la cuenta inversa: si todo saliera de una matriz binaria, exactitud \= recall·0,143 \+ (1 − FAR)·0,857. Con el MLP da *98,8 %*, no 95 %; con SVM, 97,6 % y no 93,1 %. Los árboles sí cuadran. Esas cifras no salen de una sola matriz binaria —probablemente promedios de 9 clases o particiones distintas— y *el artículo no dice cuál*, ni cómo separó entrenamiento y prueba."

= 18 · El banco y lo que no midieron (16:15–17:00)

Topología: 3 switches, 2 atacantes con slowhttptest, 2 legítimos con curl cada 5 s, servidor #raw("SimpleHTTPServer"). "Afirman que se bloqueó todo lo detectado, pero *no dan* tiempo de detección, tiempo de bloqueo, falsos positivos en vivo ni carga del controlador. Y el modelo se entrenó con paquetes de una red normal pero clasifica flujos OpenFlow: no midieron la exactitud en su propio banco."

= 19 · Límites del diseño (17:00–17:45)

"Cada flujo HTTP → _packet\-in_ → controlador → JSON → IDS. Con miles de clientes, el defensor se vuelve el cuello de botella; un atacante podría inundar justo ese camino. La regla por IP castiga a todos detrás de un NAT. Ellos proponen muestrear flujos y filtros EWMA/Kalman. Paradoja: querían evitar umbrales y la mitigación tiene tres sin justificar."

= 20 · Aportes reales (17:45–18:30)

Tres: desacople IDS/controlador por API (cambiar el modelo sin tocar ONOS), clasificar el *tipo* de ataque (1–8) y la mitigación gradual con histéresis.

= 21 · Relación con el Capstone (18:30–19:30)

"Coincidimos en ONOS, detector fuera del controlador y bloqueo con reglas de ONOS. Diferimos en tres cosas: no subimos flujos al controlador —leemos contadores cada 5 s—; la firma es explícita —muchas conexiones, largas y casi vacías, N \= 80—; y medimos lo que B1 no mide: bloqueo a los *29,5 s* y ningún legítimo bloqueado. Lo que les tomaríamos: la mitigación gradual para orígenes dudosos."

= 22 · Conclusión (19:30–20:00)

Leer las tres frases. Repetir el hilo conductor.

= 23 · Referencia (—)

Dejar en pantalla durante las preguntas.

= Preguntas probables

- *¿Por qué el MLP le gana a los árboles?* Según los autores, sus capas ocultas combinan rasgos como duración de la conexión; además los árboles sufren con clases desbalanceadas (14 % de ataques) y tienden a la clase mayoritaria. Ellos no hicieron un análisis de importancia de rasgos.
- *¿Qué es exactamente un «flujo» aquí?* El registro de flowtbag: conexión identificada por la 5\-tupla con 44 estadísticas (duraciones, tamaños, tiempos entre paquetes…). La 5\-tupla se quitó para entrenar.
- *¿Por qué 10 %, 5 % y 30 %?* No lo justifican; son parámetros de diseño. Paradoja: querían evitar umbrales afinados a mano, y la mitigación tiene tres. Proponen EWMA o Kalman como trabajo futuro.
- *¿Cómo descarta «con probabilidad» un switch OpenFlow?* El artículo no lo explica. OpenFlow no tiene una acción directa de «descartar con probabilidad p» (se podría aproximar con un grupo _select_ con pesos). Como cada flujo HTTP ya sube al controlador, lo más simple es que la app decida flujo por flujo si lo deja pasar; pero es una inferencia nuestra.
- *¿La regla de 7 días no castiga a una IP compartida (NAT)?* Sí: bloquea IP \+ puerto destino, así que todos los usuarios detrás de esa IP pierden el servicio. No lo discuten.
- *¿Por qué decías que HULK no es de baja tasa?* HULK y GoldenEye generan muchas peticiones HTTP únicas para saturar; Slowloris y compañía mandan poco y retienen conexiones. El título habla de LR\-DDoS, pero 4 934 de los 18 956 flujos de ataque son de herramientas de inundación.
- *¿Podían haber reportado el tiempo de detección?* Sí: con la regla de los 19 flujos, el tiempo depende de cuántas conexiones abre el atacante y de cuántas el IDS acierta. Tenían todo para medirlo (logs con hora en la fig. 5) y no lo reportaron.
- *¿Por qué ustedes no usaron ML?* Con un solo perfil de ataque y sin dataset propio, un umbral explicable se calibra con experimentos (E1–E5) y se justifica número por número. B1 muestra el costo del ML: depende del dataset y su exactitud engaña con clases desbalanceadas.
- *¿El 95 % es comparable con su 29,5 s?* No: B1 mide clasificación de flujos sobre un dataset; nosotros medimos tiempo hasta el bloqueo y falsos positivos en vivo. Son preguntas distintas.
