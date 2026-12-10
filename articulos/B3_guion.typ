// Generado por build_guiones.py a partir de B3_guion.md. No editar a mano.
#set document(title: "Guion: resumen del artículo B3 (≈ 3:30 min)")
#set page(paper: "a4", margin: (x: 0.75cm, y: 0.7cm), columns: 2,
  footer: context [#set text(6.5pt); Guion · Resumen del artículo B3 · Redes de Banda Ancha · Capstone #h(1fr) #counter(page).display("1 / 1", both: true)])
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
  #align(center)[#text(size: 12.5pt, weight: "bold")[Guion: resumen del artículo B3 (≈ 3:30 min)]]
  #v(-0.2em)
  #text(size: 7.8pt)[Deck: #raw("/presentations/sdn-slowloris-sdmm") en Sup\-rYuriNotes (12 láminas, tecla #raw("N") muestra las notas). Artículo: John y Nagappasetty (2022), _An approach for slow distributed denial of service attack detection and alleviation in software defined networks_, Indonesian Journal of Electrical Engineering and Computer Science 25(1), 404–413. DOI 10.11591/ijeecs.v25.i1.pp404\-413. Las páginas de abajo son las de la revista (p. 404 \= primera del PDF).]
  #table(columns: (auto, 1fr, auto) * 2, inset: (x: 3pt, y: 1.6pt), stroke: 0.4pt + luma(140),
    fill: (_, r) => if r == 0 { luma(220) },
    [*\#*], [*Lámina*], [*Tiempo*], [*\#*], [*Lámina*], [*Tiempo*],
    [1], [Portada], [0:00–0:15], [7], [Resultados], [1:55–2:15],
    [2], [Problema], [0:15–0:35], [8], [Qué miden sus cifras], [2:15–2:40],
    [3], [Arquitectura], [0:35–0:55], [9], [Limitaciones], [2:40–2:55],
    [4], [Método], [0:55–1:20], [10], [Relación con el proyecto], [2:55–3:15],
    [5], [Ventanas y tiempo], [1:20–1:40], [11], [Conclusión], [3:15–3:30],
    [6], [Banco], [1:40–1:55], [12], [Referencia], [—],
  )
  #text(size: 7.8pt)[*Cómo leer esto:* lo que va entre «comillas» se dice tal cual; lo demás son indicaciones para el que expone.]
]

= 1 · Portada (0:00–0:15)

«Resumimos un artículo de IJEECS de 2022. Propone SDMM, un mecanismo dentro del controlador Ryu que detecta Slowloris porque sus ráfagas de bytes salen del mismo tamaño. Lo elegimos porque prueba clientes en red lenta, como nuestro E5.»

= 2 · Problema (0:15–0:35)

«Slowloris abre 150 conexiones con Apache2 y manda un GET incompleto cada 15 s; los hilos se agotan. Con HTTP/2 las 150 peticiones viajan en una sola conexión y el servidor no cae, pero el atacante sigue mandando ráfagas.»

= 3 · Arquitectura (0:35–0:55)

Recorrer 1–2–3. «El monitor de Ryu lee los contadores de bytes del switch cada 20 s. Si un cliente parece atacante, Ryu desvía hacia sí su tráfico y lo retiene. Si se confirma, lo descarta y anota su MAC; si no, entrega lo retenido.»

= 4 · Método (0:55–1:20)

«Una ráfaga es lo que creció el contador entre dos lecturas. Con las 4 primeras calculan la esperanza E(B) y σ; con las 4 siguientes, E(S). Si E(S) cae en E(B) ± kσ, suma un intento. La premisa: un guion repite ráfagas iguales y un cliente lento no.»

= 5 · Ventanas y tiempo (1:20–1:40)

«Hacen falta 3 ventanas de 4 ráfagas: 12 ráfagas de 20 s, 240 s por nuestra cuenta, el piso de lo que reportan. Eligieron Nth \= 3 para bloquear antes del timeout de 300 s de Apache2.»

= 6 · Banco (1:40–1:55)

«Mininet con 50 clientes y un SimpleHTTPServer de 7 conexiones; red física con un Zodiac FX, 2 clientes y Apache2 con HTTP/1.1 y HTTP/2. La red lenta varía ancho de banda y retardo, pero no dicen cuánto.»

= 7 · Resultados (1:55–2:15)

«Los 13 casos se detectan entre 240 y 280 s. Exactitud balanceada: 100 % en red normal, 95 % en la red lenta de Mininet y 98 % en la red física lenta y con HTTP/2.»

= 8 · Qué miden sus cifras (2:15–2:40)

«El resumen dice 98 % en red lenta, pero ese 98 % es la red física; Mininet da 95 %. Y esas filas suman 19 pruebas con ataque, no 20: con FN \= 0 la fórmula daría 100 %; con un falso negativo da 97,5 %.»

= 9 · Limitaciones (2:40–2:55)

Elegir dos: el k impreso hace que el paso 9 se cumpla siempre y no dan el k real; y no publican los parámetros de la red lenta ni cómo generan los casos sin ataque.

= 10 · Relación con el proyecto (2:55–3:15)

«Los dos leemos contadores de flujo, sin capturar paquetes. Ellos miran ráfagas por cliente; nosotros contamos conexiones lentas por origen, y bloqueamos a los 29,5 s frente a sus 240 s. Nuestro límite: su Slowloris por HTTP/2 es 1 conexión y nunca llegaría a N \= 80.»

= 11 · Conclusión (3:15–3:30)

Leer los tres títulos. Cerrar con: «SDMM cubre el Slowloris por HTTP/2, que nuestro detector no contaría».

= 12 · Referencia (—)

Dejarla en pantalla para preguntas.

= Preguntas probables

- *¿Por qué no usaron el tamaño de ráfaga ustedes?* Con 20 s entre lecturas y 3 ventanas de 4 ráfagas, SDMM tarda al menos 240 s (cálculo nuestro sobre su algoritmo); nuestro detector bloquea a los 29,5 s. Contar conexiones lentas por origen bastó para nuestro ataque (más de 330 lentas del atacante frente a 34 como máximo de un legítimo).
- *¿Su red lenta es comparable con nuestro E5?* En la idea sí: los dos buscan que un cliente lento legítimo no quede bloqueado. En los datos no: B3 no publica ancho de banda ni retardo, ni describe los 20 casos sin ataque por escenario (TN \= 20, tabla 8, p. 412). Nuestro E5 barre 45 combinaciones de N, D y T sobre flujos grabados; el usuario lento nunca pasó de 7 conexiones lentas.
- *¿Qué pasa con HTTP/2 en nuestro detector?* Las 150 peticiones van en una conexión TCP (p. 406): para ONOS es un flujo, lejos de N \= 80. En el artículo ese ataque tampoco tumbó el servidor (pp. 405–406), pero SDMM lo marcó.
- *¿Qué tomarían de B3?* Una señal por cliente que no dependa del número de conexiones, como la regularidad de los bytes por flujo, para cubrir HTTP/2 y ataques repartidos.
- *¿Por qué bloquean por MAC?* El artículo solo dice que la MAC va a una lista negra (p. 406). Lectura nuestra: una MAC identifica al cliente solo dentro de su segmento de capa 2; detrás de un router todos comparten la MAC del gateway. Nosotros bloqueamos por IP de origen con la ACL de ONOS.
- *¿El 100 % es confiable?* Son 20 pruebas con ataque y 20 sin ataque por escenario (p. 411), con 2 clientes en la red física (p. 412). Es un banco pequeño y la tabla 8 tiene filas que no cuadran (lámina 8).

= Cifras y páginas (revista)

- DOI, volumen, número y páginas: encabezado, p. 404. Recibido 22\-jun\-2021, aceptado 1\-dic\-2021, CC BY\-SA: p. 404.
- Resumen: Mininet \+ SimpleHTTPServer, Zodiac FX \+ Ryu \+ Apache2, 240–280 s, 100 % y 98 %: p. 404.
- Slow DoS manda tráfico legítimo por conexiones legítimas: p. 404. Una sola máquina tumba el servidor, GET incompleto a intervalos regulares, HTTP/2 multiplexa y Slowloris por defecto no lo tumba: p. 405.
- Ataques de más de 60 s; 150 conexiones por defecto; GET incompleto cada 15 s; pool de hilos agotado; HTTP/2 con las 150 peticiones en una conexión y servidor en pie; SDMM en Ryu con dos fases; lectura cada 20 s; MAC a lista negra: p. 406.
- Tabla 1 (Nth \= 3, 4 ráfagas por intento, 7 conexiones en SimpleHTTPServer y 150 en Apache2) y algoritmo de 16 pasos (k \= |E(B) − E(S)| / σ en el paso 8; rango E(B) ± kσ en el paso 9; flow\_counter \> 13 en el paso 15): p. 406.
- Ecuaciones (1)–(3), ráfaga \= diferencia del contador de bytes entre 2 lecturas, k como factor de tolerancia, desvío y retención en el controlador, ≈ 260 s, premisa sobre clientes lentos: p. 407.
- Nth \= 3 para quedar bajo los 300 s del timeout de Apache2: p. 407. Mininet: 50 clientes, 1 SimpleHTTPServer, 2 OVS, 1 Ryu, hasta 4 atacantes: p. 407.
- 7 conexiones simultáneas, figs. 1–3, detección en 260–280 s: p. 408.
- Tablas 2, 3 y 4; en el caso 2 el segundo atacante no consigue hilos; red lenta \= variar ancho de banda y retardo de los enlaces cliente–OVS; red física con 2 clientes, 1 Apache2, 1 Zodiac FX: p. 409.
- 150 conexiones y pool agotado; fig. 6; tabla 5 (23 746 B / 240 s, 20 617 B / 260 s); 129 \+ 127 sockets hasta el máximo de 256 de Apache2; tabla 6: p. 410.
- HTTP/2: tabla 7 (26 024 B y 25 260 B, 260 s), 240–260 s antes de los 300 s; 20 pruebas por escenario: p. 411.
- Ecuación (4), tabla 8, preferencia por exactitud sobre tiempo, 100 % y 98 %, límite de 2 clientes y 1 servidor: p. 412.

*Cálculos nuestros* (lo dice la lámina):

- 12 ráfagas × 20 s \= 240 s: 4 de referencia \+ 4 de sospecha (Ni \= 2) \+ 4 de confirmación (Ni \= 3), con 13 lecturas.
- Con (1) y (2), E(B) \= Σb² / Σb: pondera las ráfagas grandes; no es la media simple.
- Con el k del paso 8, kσ \= |E(B) − E(S)| y el rango del paso 9 contiene siempre a E(S).
- Tabla 8 con BACC \= ½ (TP/(TP\+FN) \+ TN/(TN\+FP)): filas 1–4 coinciden; filas 5 y 6 (TP \= 19, FN \= 0) darían 100 %; con FN \= 1, (0,95 \+ 1)/2 \= 97,5 % ≈ 98 %.
- Ecuación (4) tal como está impresa, TP/(TN\+FN) \+ TN/(TN\+FP): en la fila 1 da 20/20 \+ 20/20 \= 2 (200 %).
- 240 / 29,5 ≈ 8,1 veces.

= Hallazgos de la lectura crítica

- El paso 8 define k a partir de la misma diferencia que compara el paso 9, así que la condición se cumple siempre; el texto llama a k «factor de tolerancia» (p. 407) pero no da su valor.
- El 98 % en «redes lentas» del resumen y la conclusión (pp. 404 y 412) sale de la red física; en Mininet la red lenta da 95 % en los dos escenarios (tabla 8).
- En la tabla 8, las filas de Zodiac FX en red lenta y HTTP/2 suman TP \+ FN \= 19, no 20, y con FN \= 0 su exactitud balanceada sería 100 %, no 98 %.
- La ecuación (4) impresa no divide entre 2 y usa TN \+ FN en el primer denominador.
- No se publican el ancho de banda ni el retardo de la red lenta, ni cómo se generan los 20 casos sin ataque.
- Que un cliente lento legítimo no repita ráfagas se afirma (p. 407) pero no se mide aparte.
- Con 1 atacante y 150 conexiones dicen que el pool de Apache2 se agota (pp. 409–410), pero en el caso 2 de red lenta el límite es 256 conexiones (p. 410).
- La fig. 1 rotula el servidor de Mininet como «Apache2 (HTTP1.1/HTTP2)», mientras el texto dice SimpleHTTPServer (pp. 407–408).
- Tiempos que no coinciden del todo con las tablas: «260–280 s» en red normal de Mininet (p. 408) frente a 260 s en ambos casos (tabla 2); «240–260 s» en HTTP/2 (p. 411) frente a 260 s en ambos casos (tabla 7).
- La conclusión dice que basta con que «4 ráfagas consecutivas» caigan en rango (p. 412), pero el algoritmo pide Nth \= 3 intentos de 4 ráfagas cada uno (p. 406). El nombre también cambia: «Slowloris detection and mitigation mechanism» (p. 405) frente a «slow DoS detection and mitigation» (p. 412).
