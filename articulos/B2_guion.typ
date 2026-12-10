// Generado por build_guiones.py a partir de B2_guion.md. No editar a mano.
#set document(title: "Guion: resumen del artículo B2 (≈ 3:30 min)")
#set page(paper: "a4", margin: (x: 0.75cm, y: 0.7cm), columns: 2,
  footer: context [#set text(6.5pt); Guion · Resumen del artículo B2 · Redes de Banda Ancha · Capstone #h(1fr) #counter(page).display("1 / 1", both: true)])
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
  #align(center)[#text(size: 12.5pt, weight: "bold")[Guion: resumen del artículo B2 (≈ 3:30 min)]]
  #v(-0.2em)
  #text(size: 7.8pt)[Deck: #raw("/presentations/sdn-slowddos-mitigacion") en Sup\-rYuriNotes (12 láminas, tecla #raw("N") muestra las notas). Artículo: Lukaseder, Maile, Erb y Kargl (2018), _SDN\-assisted network\-based mitigation of slow DDoS attacks_, SecureComm 2018, Springer LNICST 255, pp. 102–121. *Leímos el preprint arXiv:1804.06750v1*: todas las páginas de abajo son las del preprint (p. 1 \= portada del PDF), no las del libro.]
  #table(columns: (auto, 1fr, auto) * 2, inset: (x: 3pt, y: 1.6pt), stroke: 0.4pt + luma(140),
    fill: (_, r) => if r == 0 { luma(220) },
    [*\#*], [*Lámina*], [*Tiempo*], [*\#*], [*Lámina*], [*Tiempo*],
    [1], [Portada], [0:00–0:15], [7], [Resultados], [1:55–2:15],
    [2], [Problema], [0:15–0:35], [8], [Qué miden sus cifras], [2:15–2:40],
    [3], [Marco previo], [0:35–0:50], [9], [Limitaciones], [2:40–2:55],
    [4], [Arquitectura], [0:50–1:15], [10], [Relación con el proyecto], [2:55–3:15],
    [5], [Método], [1:15–1:40], [11], [Conclusión], [3:15–3:30],
    [6], [Banco], [1:40–1:55], [12], [Referencia], [—],
  )
  #text(size: 7.8pt)[*Cómo leer esto:* lo que va entre «comillas» se dice tal cual; lo demás son indicaciones para el que expone.]
]

= 1 · Portada (0:00–0:15)

«Resumimos un artículo de SecureComm 2018; leímos el preprint de arXiv. Propone detectar y bloquear DoS lentos desde la red, con SDN, sin tocar el servidor. Lo elegimos porque es nuestra misma idea.»

= 2 · Problema (0:15–0:35)

«Slowloris manda el GET y luego una cabecera inventada cada 15 s. Nunca cierra la petición y el hilo del servidor queda tomado. Cumple HTTP y casi no gasta ancho de banda. Acortar timeouts en Apache corta también a los clientes lentos de verdad.»

= 3 · Marco previo (0:35–0:50)

«Los autores ya tenían un marco SDN de 2017 que frenaba inundaciones a 10 Gbps. Aquí le agregan esquemas para ataques lentos y RST al servidor. A diferencia de Hong et al., el servidor no colabora.»

= 4 · Arquitectura (0:50–1:15)

Recorrer 1–2–3. «Si el servidor deja de responder, Ryu ordena espejar su tráfico hacia Bro. Bro marca IP y Ryu las bloquea, y además manda RST al servidor para liberar los hilos sin esperar el timeout.»

= 5 · Método (1:15–1:40)

«Dos rasgos: tasa de paquetes baja (LPR) y espaciado parejo (PDU): con tres paquetes seguidos, un guion deja las dos distancias casi iguales. Juntos dan LPR\-PDU. Un solo paquete sospechoso basta para marcar al cliente.»

= 6 · Banco (1:40–1:55)

«No hay topología física: entrenan umbrales con 24 h de tráfico real, prueban con 8 días de la misma red y con otra red de 2004. Suman 49–50 atacantes de slowloris, slowhttptest y una variante propia. Métrica: exactitud balanceada.»

= 7 · Resultados (1:55–2:15)

«LC, MPR y PRV solo sirven contra slowhttptest. LPR\-PDU llega a 0,995 y no se le escapa ningún atacante, pero con un umbral distinto por ataque. Con LPR\-PDU sin handshake, slowloris tarda 211 s de media en detectarse.»

= 8 · Qué miden sus cifras (2:15–2:40)

«Si se detecta a todos, la exactitud balanceada es 0,5 más la mitad de los legítimos bien clasificados. Con un mismo par de umbrales, 0,926 significa 14,8 % de legítimos bloqueados: 1261 clientes en ocho días. En la otra red, casi la mitad.»

= 9 · Limitaciones (2:40–2:55)

Elegir dos: todo se evalúa sobre trazas (no se mide el bloqueo ni la recuperación del servidor), y cada atacante abre una sola conexión. Si sobra tiempo: el 0,992 de la discusión no coincide con el 0,995 de la tabla 4.

= 10 · Relación con el proyecto (2:55–3:15)

«Coincidimos en decidir fuera del controlador y bloquear con sus reglas. Diferimos en la señal: ellos copian paquetes y deciden por cliente; nosotros leemos contadores de flujo de ONOS y contamos conexiones lentas por origen. Nuestro límite: su ataque, una conexión por IP, no dispararía nuestro umbral de 80.»

= 11 · Conclusión (3:15–3:30)

Leer los tres títulos. Cerrar con: «su RST podría acortar los 92 s que tarda nuestro Apache en recuperarse».

= 12 · Referencia (—)

Dejarla en pantalla para preguntas.

= Preguntas probables

- *¿Por qué no usaron tasa y espaciado de paquetes ustedes?* ONOS nos da contadores por flujo (bytes, vida), no marcas de tiempo por paquete. Para PDU haría falta espejar tráfico a un monitor como Bro, que es lo que hace B2. Con un flujo por conexión TCP, contar conexiones lentas por origen bastó para nuestro ataque (≥ 330 lentas del atacante frente a ≤ 34 de legítimos).
- *¿Su 0,995 es comparable con nuestros 0 falsos positivos?* No directamente. B2 clasifica clientes sobre trazas de 8 días y su mejor caso igual bloquea 88 legítimos (1,0 %). Nosotros medimos en vivo, con un solo atacante y pocos clientes; E5 barre umbrales con clientes lentos.
- *¿Qué tomarían de B2?* El RST al servidor tras bloquear, para no esperar el #raw("Timeout") de Apache, y una métrica por cliente para el ataque repartido entre muchas IP que nuestro detector no ve.
- *¿Por qué exactitud balanceada?* Con 49–50 atacantes frente a hasta 8286 legítimos, decir siempre «legítimo» da 0,994 de exactitud y 0,5 de exactitud balanceada (p. 12).
- *¿Probaron en una red real?* No: la evaluación usa trazas pcap con ataques sumados. El marco de 2017 sí se probó a 10 Gbps contra inundaciones (p. 6), pero este artículo no reporta tiempos de bloqueo ni de recuperación.

= Cifras y páginas (preprint arXiv)

- Slowloris: cabecera propia tipo #raw("X-abcd: 1234"), la petición no termina: sec. 2.1, p. 3. Intervalo por defecto 15 s: p. 11.
- Detectar conexiones lentas es fácil; distinguirlas de clientes lentos, difícil: p. 4. Acortar timeouts de Apache bloquea a clientes lentos y exige al administrador: p. 7.
- Marco previo \[7\] (IEEE LCN 2017): TLS, HTTP y SYN flooding a 10 Gbps; puntaje 1 por paquete IP y 20 por TLS client hello: p. 6. Tres fases, espejo hacia el monitor, bloqueo y RST: pp. 6–7, fig. 1.
- Hong et al. \[5\] necesitan al servidor: p. 4. Operadores sin recursos y servicios de protección DDoS: p. 5.
- Seis esquemas (LC, LPR, PDU, LPR\-PDU, MPR, PRV), con y sin handshake, ≤ 2 valores por cliente: sec. 3.3, pp. 7–8. Descartados DPI y puntaje: p. 9.
- Bro 2.5, Ryu 4.6, broccoli, slowloris 0.1.4, slowhttptest 1.6, slowloris\-ng: sec. 3.4, p. 9.
- Tabla 1 (SUEE1 24 h / 1634; SUEE8 8 d / 8286; ICSI 20 min / 461): p. 10. Parámetros de ataque y 49–50 clientes: p. 11.
- Bisección, 1 strike, exactitud balanceada, 0,994 frente a 0,5, fórmula de BACC: p. 12. Tabla 2 (umbrales): p. 12.
- Tabla 3 (LC, MPR, PRV): p. 13. Tabla 4 (LPR, PDU, LPR\-PDU; 0,995; 211 s): p. 14. Tabla 5 (umbral común; 0,926 / 0,906; 13–39 s con handshake): p. 15.
- LC 3,4 %–58 % de falsos positivos; LPR 0,96–0,98: p. 15. LPR\-PDU 0,854–0,987 y 0,76–0,995: p. 16.
- Un paquete sospechoso en más de una semana basta: p. 16. Strikes: 16 → 61 s (\+281 %), 12 → 86 s (\+616 %), 53 → 67 s (\+26 %): fig. 3, p. 18.
- Discusión (0,992, entrenar por red, umbrales escalonados): p. 18. Defensa reactiva y trabajo futuro: p. 19.

*Cálculos nuestros* (lo dice la lámina): 14,8 % \= 1261 / 8503; 18,9 % \= 1603 / 8503; 49,2 % \= 277 / 563; 48,3 % \= 272 / 563; 1,0 % \= 88 / 8503; 85,2 % \= 7242 / 8503. Los denominadores 8503 y 563 son FP \+ TN de las tablas 3–5 y no coinciden con los 8286 y 461 clientes de la tabla 1.


= Hallazgos de la lectura crítica

- La evaluación es sobre trazas: no hay cifras del bloqueo, del RST ni de la recuperación del servidor.
- Cada atacante usa una sola conexión (p. 11), aunque el texto dice que el ataque abre tantas como puede (p. 15).
- Discusión 0,992 (p. 18) frente a 0,995 en la tabla 4 (p. 14); «13 a 39 s» con umbral común (p. 16) vale solo con handshake: sin él llega a 107 s (tabla 5).
- Umbrales de LC de 21 µs y 0,1 s (tabla 2) cuando el texto dice «minutos» (pp. 7–8).
- MPR se llama «low mean packet rate», pero el texto dice que la tasa media del ataque «should be high» (p. 8).
