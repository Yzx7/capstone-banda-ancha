# Investigación de artículos — Resumen de artículos del Capstone (~10 min)

Notas de lectura para preparar los resúmenes. Investigado el 2026-12-03.
PDFs del docente en `../../books/19_11_2026/`.

## A. Artículos del docente (leídos completos)

### [1] Rahman et al. (2026) — "Low-and-Slow" DDoS Detection Using Traffic Flow Analysis
- IBDAP 2026 (IEEE), DOI 10.1109/IBDAP69915.2026.11678010.
- **Qué hace:** clasificador binario XGBoost (benigno / low-and-slow) sobre atributos **de flujo**, sin mirar payload.
- **Datos:** CIC-DDoS2019 (flujos bidireccionales en CSV), carga por lotes, limpieza (inf→NaN, duplicados), etiquetas 0/1.
- **Features:** temporales (duración de flujo, IAT), de tasa (paquetes/s, bytes/s), direccionales (fwd/bwd), **idle time** (media y desv.), protocolo.
- **Modelo:** gbtree, 300 árboles, profundidad 6, lr 0,05, subsample 0,8, hist; validación Stratified 10-Fold.
- **Resultados:** accuracy 99,98 %, precision 99,98 %, recall 100 %, F1 99,99 %, AUC 99,91 %. Lo más importante: IAT, tasa de paquetes e idle time.
- **Para el proyecto:** es la **firma** que usa nuestro detector: flujos largos, tasa bajísima y mucho tiempo ocioso, medidos con contadores de flujo (en nuestro caso los de ONOS).
- **Mirada crítica:** el resumen dice dataset "in-house" pero usan CIC-DDoS2019; dice 10 folds pero "entrena en cuatro"; 99,98 % sobre un dataset público con perfiles por defecto puede estar inflado (el [5] advierte justo eso); no lo prueban en línea ni contra clientes lentos legítimos.

### [5] Reed, Dooley y Kouadri Mostefaoui (2025) — Minimal Overhead Modelling of Slow DoS Attack Detection for Resource-Constrained IoT Networks
- Future Internet 17(10), 432 (MDPI), DOI 10.3390/fi17100432.
- **Qué hace:** detecta slow GET (Slowloris), slow Read y slow POST (RUDY) con **solo 2 atributos**: longitud del paquete `lp` y tiempo entre paquetes `Δt` (captura limitada, LPC).
- **Banco real:** 2 routers Cisco 2800 (RIP, enlace serial 10.10.10.0/30), Raspberry Pi 4 como nodos, **Apache 2.4 en Ubuntu Server 20.04, MaxRequestWorkers = 150** (igual que nuestro banco), JMeter para tráfico legítimo.
- **Aporte clave:** ataques **sigilosos** (500 conexiones / 50 rpc en vez de 1000/200) y **nodos lentos legítimos (SN)** con latencia aleatoria de 1500–3000 ms. Los datasets públicos no traen ninguno de los dos.
- **Resultados:** árbol J48 (Weka): 96,2 % sin SN → 95,9 % con SN (errores LN→MN de 47 a 88). LPC: 620 678 → 4905 paquetes (−99,2 %), 396 MB → 0,52 MB (−99,8 %). Ganancia de información: lp 0,84, Δt 0,55. Corte de servicio: POST 120 s, GET 235 s, Read 240 s.
- **Modelo de costo:** A(pk) satura (96,2 → 99,2 %); MPerf = ωA·A − ωC·C; óptimo cerca de 2000–3000 paquetes (≈ 98 %). CScore: LPC 0,70 frente a FPC 0,32.
- **Para el proyecto:** justifica el experimento **E5 (falsos positivos con clientes lentos legítimos)** y el banco Apache. HTTPS no ayuda: los metadatos no cambian.

### [11] Ascencio Villagra et al. (2026) — Resilient SDN-Based Communication Architecture for Adaptive Control in Green Hydrogen Hybrid Microgrids
- Electronics 15, 2335 (MDPI), DOI 10.3390/electronics15112335. Repositorio público en GitHub.
- **Qué hace:** SDN + QoS adaptable para tráfico IEC 61850 (GOOSE < 3 ms, control < 50 ms, MMS < 500 ms, SV < 1 s) de una microrred con hidrógeno (FEED-MT, Nottingham).
- **Banco:** **GNS3 2.2.59 + Docker + OpenDaylight + 9 Open vSwitch**, OpenFlow 1.3, colas por clase (prioridad estricta para GOOSE y WFQ con medidores para las demás), reglas por RESTCONF (northbound).
- **Compara 4 escenarios:** TCP/IP, SDN sin QoS, QoS estática, SDN-AQoS.
- **Resultados:** mediana de 9,68 ms; 97,5 % de las muestras bajo 20 ms (TCP/IP 90 %, SDN sin QoS 66,7 %, QoS estática 60 %); −60 % de jitter y +49,4 % de throughput frente a TCP/IP.
- **Para el proyecto:** mismo método que nuestro laboratorio (GNS3 + OVS + controlador + API northbound) y la misma idea que la Capa 2 (proteger el tráfico crítico con TE/QoS). Hay que decir que "SDN sola no garantiza nada sin política de QoS".

### [16] Alotaibi (2025) — A tutorial on software-defined networks emulation
- Journal of Engineering Research 13, 666–673 (Elsevier), DOI 10.1016/j.jer.2023.12.005.
- **Qué hace:** tutorial para montar Mininet + ONOS: instalación (git, Bazel), topologías single/linear/tree/personalizada en Python (Abilene), `--controller remote`, CLI de ONOS (`devices`, `links`, `hosts`, `flows`, `paths`, `apps -a -s`), activar `org.onosproject.fwd`.
- **Para el proyecto:** respalda el uso de ONOS como plataforma y explica por qué sin `fwd` no hay ping. Sirve más para la Tarea 06 que para el resumen.

## B. Artículos adicionales encontrados (para elegir)

Ordenados por cercanía al proyecto (DoS lento + SDN + mitigación automática).

| # | Referencia | Por qué sirve | Estado |
|---|-----------|---------------|--------|
| B1 | Pérez-Díaz, Amezcua Valdovinos, Choo y Zhu (2020). *A flexible SDN-based architecture for identifying and mitigating low-rate DDoS attacks using machine learning.* IEEE Access 8, 155859–155872. DOI 10.1109/ACCESS.2020.3019330 | **Lo más cercano a nuestro proyecto:** ONOS + Mininet, IDS con ML (J48, RT, REP Tree, RF, MLP, SVM) + IPS que bloquea por el controlador; detecta el 95 % de los LR-DoS y mitiga todo lo detectado. Lo cita el [1]. | Acceso abierto (IEEE Access) |
| B2 | Lukaseder, Maile, Erb y Kargl (2018). *SDN-assisted network-based mitigation of slow DDoS attacks.* SecureComm 2018, Springer LNICST, 102–121. DOI 10.1007/978-3-030-01704-0_6 (arXiv 1804.06750) | Detecta en la red, sin tocar el servidor, por tasa de paquetes y regularidad del espaciado; el controlador instala reglas de bloqueo. Es nuestra arquitectura (detector externo → controlador → drop). | arXiv libre |
| B3 | John y Nagappasetty (2022). *An approach for slow distributed denial of service attack detection and alleviation in software defined networks.* IJEECS 25(1), 404–413 | SDMM contra Slowloris en Apache2 (HTTP/1.1 y HTTP/2) con Ryu + Zodiac FX: 100 % en red normal y 98 % en red lenta, mitigación en 240–280 s. Considera la red lenta, como el [5]. | Acceso abierto |
| B4 | John y Nagappasetty (2023). *An intelligent system to detect slow denial of service attacks in software-defined networks.* IJECE 13(3), 3099–3110. DOI 10.11591/ijece.v13i3.pp3099-3110 | ISSDM: ML/DL (destaca MLP) contra Slowloris en Apache2 y Nginx, con selección de atributos (chi², t-test, ganancia de información). | Acceso abierto |
| B5 | Murthy, John y Nagappasetty (2023). *Hypertext transfer protocol performance analysis in traditional and software defined networks during Slowloris attack.* IJECE 13(4), 4268–4279 | Compara red tradicional y SDN bajo Slowloris; umbrales de tiempo de conexión y latencia por Monte Carlo. Sirve para el argumento de "por qué SDN". | Acceso abierto |
| B6 | Ganeshan y Ramasamy (2026). *A systematic review of machine-learning-based detection of DDoS attacks in software-defined networks.* Future Internet 18(2), 109. DOI 10.3390/fi18020109 | Revisión PRISMA reciente: dominan los clasificadores simples y crecen los híbridos. Sirve de marco para ubicar [1], [5] y B1. | Acceso abierto |
| B7 | Hassan et al. (2024). *An entropy and machine learning based approach for DDoS attacks detection in software defined networks.* Scientific Reports 14, 18159 | Entropía + ML, también para ataques de baja tasa. Alternativa estadística a nuestro umbral. | Acceso abierto |

**B1, B2 y B3 leídos completos (2026-12-03)** y convertidos en presentaciones web en Sup-rYuriNotes: `/presentations/sdn-lrddos-ml`, `/presentations/sdn-slowddos-mitigacion` y `/presentations/sdn-slowloris-sdmm`; los guiones están en `B1_guion.md`, `B2_guion.md` y `B3_guion.md`. B4 y B5 solo se leyeron por el resumen o los metadatos.

## C. Huecos

- No apareció ningún artículo que use **Prometheus/Grafana** como parte del método de detección. Es un aporte nuestro que se puede remarcar.
- Tampoco hay artículos de DoS lento en redes **híbridas MPLS + SDN**: es otro aporte del proyecto.

## Fuentes de la búsqueda

- https://ieeexplore.ieee.org/abstract/document/9177002 · https://doaj.org/article/7606b3e3e34749edb7e8e747b5beae3f
- https://arxiv.org/abs/1804.06750
- https://ijeecs.iaescore.com/index.php/IJEECS/article/view/26809
- https://ijece.iaescore.com/index.php/IJECE/article/view/28473
- https://ijece.iaescore.com/index.php/IJECE/article/view/28192
- https://www.mdpi.com/1999-5903/18/2/109
- https://www.nature.com/articles/s41598-024-67984-w
- https://par.nsf.gov/servlets/purl/10185600 (ONOS + REST, Slowloris/SlowHTTP; autoría por confirmar)
