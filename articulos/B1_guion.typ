// Generado por build_guiones.py a partir de B1_guion.md. No editar a mano.
#set document(title: "Guion: resumen del artículo B1 (≈ 3:30 min)")
#set page(paper: "a4", margin: (x: 0.75cm, y: 0.7cm), columns: 2,
  footer: context [#set text(6.5pt); Guion · Resumen del artículo B1 · Redes de Banda Ancha · Capstone #h(1fr) #counter(page).display("1 / 1", both: true)])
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
  #align(center)[#text(size: 12.5pt, weight: "bold")[Guion: resumen del artículo B1 (≈ 3:30 min)]]
  #v(-0.2em)
  #text(size: 7.8pt)[\> ⚠️ *Superado (2026\-12\-14):* el profe pidió _explicación profunda_. El deck del sitio se amplió a 23 láminas; \> el guion vigente está en \[#raw("B1_profunda/guion.md")\](B1\_profunda/guion.md). Este queda como versión corta. Deck: #raw("/presentations/sdn-lrddos-ml") en Sup\-rYuriNotes (12 láminas, tecla #raw("N") muestra las notas). Artículo: Pérez\-Díaz, Amezcua Valdovinos, Choo y Zhu (2020), _IEEE Access_ 8, 155859–155872.]
  #table(columns: (auto, 1fr, auto) * 2, inset: (x: 3pt, y: 1.6pt), stroke: 0.4pt + luma(140),
    fill: (_, r) => if r == 0 { luma(220) },
    [*\#*], [*Lámina*], [*Tiempo*], [*\#*], [*Lámina*], [*Tiempo*],
    [1], [Portada], [0:00–0:15], [7], [Resultados], [2:00–2:20],
    [2], [Problema], [0:15–0:40], [8], [Qué mide el 95 %], [2:20–2:45],
    [3], [Arquitectura], [0:40–1:10], [9], [Limitaciones], [2:45–3:00],
    [4], [Mitigación], [1:10–1:30], [10], [Relación con el proyecto], [3:00–3:20],
    [5], [Dataset y modelos], [1:30–1:45], [11], [Conclusión], [3:20–3:30],
    [6], [Banco], [1:45–2:00], [12], [Referencia], [—],
  )
  #text(size: 7.8pt)[*Cómo leer esto:* lo que va entre «comillas» se dice tal cual; lo demás son indicaciones para el que expone.]
]

= 1 · Portada (0:00–0:15)

«Resumimos un artículo de IEEE Access de 2020. Propone un IPS dentro de ONOS y un IDS con aprendizaje automático en otro host para frenar DDoS de baja tasa. Lo elegimos porque es lo más parecido a nuestro detector de Slowloris.»

= 2 · Problema (0:15–0:40)

«Un LR\-DDoS manda ráfagas cortas, Tb, cada Ta segundos. La tasa media queda bajo cualquier umbral de volumen. Explota el timeout de TCP o el keep\-alive de HTTP; Slowloris es de esta familia.»

= 3 · Arquitectura (0:40–1:10)

Recorrer los pasos 1 a 6. «Lo pesado, clasificar, va fuera del controlador y se pide por una API JSON. El IDS responde 0 si es legítimo o del 1 al 8 según el tipo de ataque.»

= 4 · Mitigación (1:10–1:30)

«No bloquea al primer aviso. La IP sube 10 % la primera vez y 5 % por cada flujo marcado. Bajo 30 % no se descarta nada; al 100 % se instala la regla. Por nuestra cuenta: son 19 flujos.»

= 5 · Dataset y modelos (1:30–1:45)

«Seis modelos entrenados con el CIC DoS 2017: 132 mil flujos, y el 86 % son legítimos. Recuerden ese 86 %.»

= 6 · Banco (1:45–2:00)

«Mininet con tres switches, dos atacantes con slowhttptest y un servidor web. Ese servidor es el SimpleHTTPServer de Python.»

= 7 · Resultados (2:00–2:20)

«El MLP gana: 95 % de exactitud, 0,52 % de falsas alarmas, recall 0,95. El IPS bloqueó todo lo que el IDS detectó, pero no dan tiempos.»

= 8 · Qué mide el 95 % (2:20–2:45)

«Si 86 % de los flujos son legítimos, decir siempre 'legítimo' ya da 86 % de exactitud. Por eso J48 o REPTree llegan a 90 % y pierden la mitad de los ataques. Solo SVM y MLP pasan de 0,9 de recall.»

= 9 · Limitaciones (2:45–3:00)

Elegir dos: sin tiempos de detección ni de bloqueo, y cada flujo HTTP sube al controlador (no escala; ellos lo dejan como trabajo futuro).

= 10 · Relación con el proyecto (3:00–3:20)

«Coincidimos en ONOS, en el detector fuera del controlador y en bloquear con reglas de ONOS. Decidimos distinto: ellos con un modelo entrenado, nosotros contando conexiones lentas por origen, con umbral 80. Y medimos lo que B1 no mide: bloqueo a los 29,5 s sin falsos positivos.»

= 11 · Conclusión (3:20–3:30)

Leer los tres títulos.

= 12 · Referencia (—)

Dejarla en pantalla para preguntas.

= Preguntas probables

- *¿Por qué no usaron ML ustedes?* Con un solo perfil de ataque y sin dataset propio, un umbral explicable se calibra con E1 y E5 y se justifica número por número. B1 muestra el costo del ML: depende del dataset y su exactitud engaña si las clases están desbalanceadas.
- *¿El 95 % de B1 es comparable con nuestro resultado?* No directamente. B1 mide clasificación de flujos sobre un dataset; nosotros medimos tiempo hasta el bloqueo y falsos positivos en vivo.
- *¿Qué tomarían de B1?* La mitigación gradual por probabilidad sería una opción para un origen dudoso, en lugar de bloquear de una vez.

= Cifras y páginas (revista)

- 95 % de exactitud: resumen (p. 155859) y conclusión (p. 155870).
- Tabla 1, dataset por clase: p. 155868. Tabla 4, métricas por modelo: p. 155870.
- Mitigación 10 % / \+5 % / 30 % / 100 % / 7 días: sección IV\-B y algoritmo 3, pp. 155866–155867.
- Topología, curl cada 5 s, slowhttptest: fig. 4, p. 155867. Servidor #raw("python -m SimpleHTTPServer 80"), 50 conexiones, cabecera cada 10 s, 240 s: fig. 5, p. 155868.
- SVM RBF 87 % (lineal 85, polinómico 86, sigmoide 83); MLP 30 épocas y 3 capas ocultas: tablas 2 y 3, p. 155869.
