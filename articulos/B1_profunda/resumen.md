# Resumen de la fuente — B1 (versión profunda)

Pérez-Díaz, J. A., Amezcua Valdovinos, I., Choo, K.-K. R. y Zhu, D. (2020). *A flexible SDN-based
architecture for identifying and mitigating low-rate DDoS attacks using machine learning.*
**IEEE Access, 8**, 155859–155872. DOI 10.1109/ACCESS.2020.3019330. Acceso abierto (CC BY 4.0).
Afiliaciones: Tec de Monterrey (MX), Universidad de Colima (MX), UT San Antonio (EE. UU.).

> Única fuente de datos del deck. Las páginas son las de la revista (155859 = primera).
> Lo marcado **[cálculo nuestro]** no está en el artículo: lo derivamos de sus tablas.

---

## 1. Problema (§I–II-A, pp. 155859–155861)

- **LR-DDoS** no inunda la red: dispara mecanismos del protocolo (RTO de TCP, control de congestión,
  *keep-alive* de HTTP) para agotar recursos del servidor.
- Origen: *shrew attacks* de Kuzmanovic y Knightly [1] → ráfagas cortas periódicas que fuerzan a TCP
  a entrar en *retransmission timeout*.
- **Modelo de 4 parámetros (fig. 1):** `Ta` periodo, `Tb` ancho de ráfaga, `Rb` tasa de la ráfaga,
  `s` instante de inicio. La tasa media queda baja.
- Varias fuentes F1…Fn con los mismos Ta, Tb, Rb = *group flow*. Clasificación de Zhang [19]:
  **AFI** (mismo patrón, distinto `s` → más frecuencia), **AWI** (ráfagas pegadas → ráfaga n veces
  más ancha), **ARI** (fuentes simultáneas → `Rb` se suma), **MI** (combinaciones).
- Por qué casi no se reporta (Wu [16]): exige sincronización, se confunde con fallas de equipo/línea,
  y los operadores no lo declaran sin evidencia.
- Detección clásica: por **firma** (patrones en cabeceras) o por **anomalía** (modelo de tráfico
  normal). Casi toda la detección LR-DDoS usa **umbrales**, y calcular el umbral óptimo es el problema.
- Mitigación clásica: a veces exige actualizar firmware de routers.

## 2. SDN (§II-B, pp. 155861–155862)

- Plano de aplicación (IDS, IPS, DPI, monitoreo), de control (controlador con vista global), de datos
  (switches que siguen tablas de flujo y reportan estadísticas). APIs northbound y southbound (fig. 2).
- Ventaja que explotan: aplicaciones sobre el controlador → se puede usar cualquier librería (ML/DL).

## 3. Trabajos previos (§III, pp. 155862–155864)

| Trabajo | Idea | Debilidad que señalan los autores |
|---|---|---|
| Xiang [7] | Entropía generalizada + *traceback* | Valores a calcular de antemano y reajustar por red |
| Baskar [23] | Dispositivos AADS por LAN, entropía | Hay que poner equipos en cada red y conocer el modelo de tráfico |
| Kumawat y Meena [24] | Entropía por flujo vs umbrales, NS-2 | Sin forma clara de fijar el umbral de cada flujo |
| Bhuyan [25] | Compara entropías Hartley/Shannon/Rényi | Requieren muchos datos |
| Bhuyan [26] | Correlación de rango parcial | No claro con una sola fuente atacante |
| Zhang [28] / Kieu [30] | *Congestion Participation Rate* (CPR) en RED | Umbral fijo (Kieu lo hace adaptativo) |
| Bhuyan y Elmroth [31] | *Generalized Total Variation*, 98,57 % | Depende de elegir bien el umbral |
| **Hong [32] — SHDA** | App SDN: transacción HTTP incompleta + conexiones abiertas > umbral → regla de bloqueo | El atacante puede variar el periodo y burlar los *timeouts* |
| Wu [33] | Factorization Machine, 4 rasgos (vida de regla, paquetes, dispersión de bytes y de intervalos) | — (señalan que la TCAM del switch es atacable [34]) |
| Li [35] | Contenedores: lista blanca vs desconocidos | Costoso en CPU y memoria |
| Zhang [36] | Entropía de PSD + SVM | — |
| Liu [8] | DCNN + Q-Learning | Solo simulado |

Hilo común que usan para motivarse: **los umbrales hay que afinarlos por red** → proponen ML.

## 4. Arquitectura (§IV, fig. 3, pp. 155864–155867)

- **IPS** = aplicación sobre **ONOS**, 3 submódulos: *Flow Management* (detecta flujos HTTP),
  *Suspicious Attackers Management* (lista negra con probabilidad), *Mitigation Management* (genera
  reglas).
- **IDS** = proceso aparte en **otro host** (en el banco, **Windows 10**), 3 submódulos:
  *Identification API*, *ML Model Selection*, *Identification*.
- Comunicación por **JSON** (petición/respuesta); la API es independiente de lenguaje y *framework*;
  el IDS puede usar GPU; conviene ubicarlo **cerca** del controlador por latencia.
- **Seis pasos (fig. 3):** (1) el IPS instala en el switch una regla que captura cabeceras HTTP;
  (2) el flujo que coincide sube por el canal seguro al controlador; (3) *Flow Management* arma un JSON
  con las cabeceras e indica qué modelo usar; (4) la API elige el modelo y clasifica → responde JSON;
  (5) lista negra; *Mitigation* busca probabilidades de 100 %; (6) la regla se instala vía ONOS.
- El objeto *flow* usa los atributos de **flowtbag**. El campo `Classifier` es un *string* con el
  nombre del modelo.
- **Respuesta del IDS: 0 = legítimo; 1–8 = tipo de ataque** (DDoSSim, GoldenEye, HULK, RUDY,
  SlowBody2, Slow Headers, Slowloris, Slow Read).
- Hoy es IDS de **anomalía**; proponen un híbrido firma → anomalía en cadena (*daisy chain*).
- Algoritmos 1 (IDS), 2 (IPS: extrae rasgos, arma JSON, envía) y 3 (mitigación).

### Mitigación (§IV-B, algoritmo 3, pp. 155866–155867)

- Primera detección de una IP → entra a la lista negra (*flow drop probability table*) con **10 %**.
- Cada flujo más que el IDS marca como ataque → **+5 %**.
- **Menos de 30 %:** no se descarta nada (protege a legítimos mal clasificados).
- **Desde 30 %:** función de descarte probabilístico (ej. con 60 % descarta ~6 de cada 10 flujos).
- **100 %:** regla de bloqueo inmediata por **IP de origen + puerto TCP/UDP de destino**.
- La regla expira a los **7 días** "con intervención manual del administrador"; la probabilidad vuelve
  a 0 % y la IP se analiza de nuevo.
- **[cálculo nuestro]** p = 10 + 5·(k−1) en el k-ésimo flujo marcado → **30 % en el 5.º**, **100 % en
  el 19.º**. Los 4 primeros flujos marcados pasan sin descarte.
- Ambigüedad del pseudocódigo: las líneas 2–4 agregan la IP a la lista y la línea 5 pregunta "si ya
  está en la lista" — tal como está escrito, la primera detección ya cumpliría esa condición.
- Afirman que el controlador "se mantiene estable sin cambios significativos" con IPS + IDS. **No dan
  números** de CPU ni memoria.

## 5. Banco experimental (§V-A, figs. 4–5, pp. 155867–155868)

- **Mininet** en VM de **VirtualBox** + **ONOS** (eligen VirtualBox porque ONOS da un entorno
  dockerizado listo). *Reactive Forwarding* activo.
- Primera versión: 2 clientes atacantes + 2 legítimos. Versión mejorada (fig. 4): **3 switches**, cada
  uno su red: SW1 = Legítimo 1 (10.0.1.1) + Atacante 1 (10.0.1.2); SW2 = Legítimo 2 (10.0.2.1) +
  Atacante 2 (10.0.2.2); SW3 = servidor web (10.0.3.1). ONOS en 172.17.0.1.
- Legítimos: **curl** con función pseudoaleatoria, **cada 5 s** (configurable).
  Atacantes: **slowhttptest** (Slowloris, Slow Headers, RUDY…).
- Guion: el Atacante 2 empieza legítimo y luego se suma al ataque.
- Fig. 5: servidor `python -m SimpleHTTPServer 80`; slowhttptest *Slow Headers* con **50 conexiones,
  50 conexiones/s, dato de seguimiento cada 10 s, timeout de sonda 5 s, duración 240 s**; a los 75 y
  90 s marca **service available: NO**; el log de ONOS (`HttpDdosDetector`) imprime
  "Detected SLOWHEADERS attack flow" intercalado con "Detected normal flow".
- Probaron "más hosts y dispositivos" con desempeño "estable y aceptable" — **sin cifras**.
- Justifican atacar un servidor web: es de los servicios más usados y vulnerables, y tiene menos
  recursos que el controlador ("si protege al servidor, protegerá al controlador").

## 6. Dataset (§V-B, tabla 1, p. 155868)

- **CIC DoS Dataset (2017)**: según los autores, el único público con LR-DDoS (NSL-KDD = R2L/U2R/DDoS
  general; CIC DoS 2019 = reflexión/explotación).
- Quitan **IP de origen/destino, puertos y protocolo** ("no aportan información relevante").
- Era de paquetes de red convencional → **flowtbag** lo convierte a flujos (44 rasgos de entrada →
  flujos con los mismos 44).

| Tipo | Flujos | % |
|---|---:|---:|
| Legítimo | 113 438 | 85,68 |
| DDoSSim | 2 185 | 1,65 |
| GoldenEye | 661 | 0,50 |
| H.U.L.K. | 2 088 | 1,58 |
| R.U.D.Y. | 2 070 | 1,56 |
| SlowBody2 | 4 391 | 3,32 |
| Slow Headers | 3 185 | 2,41 |
| Slowloris | 2 912 | 2,20 |
| Slow Read | 1 464 | 1,11 |

- **[cálculo nuestro]** Total **132 394** flujos; ataques **18 956 (14,3 %)**. Familia "lenta" (RUDY,
  SlowBody2, Slow Headers, Slowloris, Slow Read) = 14 022; herramientas de inundación HTTP (DDoSSim,
  GoldenEye, HULK) = 4 934. HULK y GoldenEye son *floods* de capa 7, no de baja tasa.
- **No describen la partición entrenamiento/prueba** ni validación cruzada.

## 7. Modelos e hiperparámetros (§IV-A, §V-C, tablas 2–3, pp. 155865–155869)

| Modelo | Librería | Parámetros óptimos (tabla 2) |
|---|---|---|
| J48 (C4.5) | Weka | 2 instancias por hoja, 3 *folds* de poda por error reducido, semilla 1 |
| Random Tree | Weka | 12 atributos al azar, 27 instancias mín. por hoja, profundidad máx. 23, 5 *folds* de *backfitting* |
| REPTree | Weka | profundidad máx. 28 |
| Random Forest | — | profundidad infinita, 50 árboles, 7 atributos por árbol |
| SVM | Scikit-Learn 0.23 | kernel RBF, C = 7,3039, γ = 0,0859 |
| MLP | TensorFlow 2.0 + Scikit-Learn 0.23 | 30 épocas, 5 capas (entrada, **3 ocultas**, salida) |

- Búsqueda aleatoria + búsqueda en rejilla (el texto la llama "gradient search").
- **SVM por kernel (tabla 3, subconjunto):** lineal 85 %, polinómico 86 %, **RBF 87 %**, sigmoide 83 %.
- Descartados por bajo desempeño: red neuronal simple de 3 capas y AdaBoostM1.
- Eligen MLP por la literatura [48]–[55] y por ser adecuado para datos tabulares.

## 8. Métricas y resultados (§VI, tabla 4, fig. 6, pp. 155869–155870)

Fórmulas: Accuracy = (TP+TN)/(TP+TN+FN+FP); FAR = FP/(TN+FP); Precision = TP/(TP+FP);
Recall = TP/(TP+FN); F1 = 2·P·R/(P+R).
**Error del texto:** define FN como "flujo normal mal clasificado" y FP como "flujo de ataque mal
clasificado" — están **invertidas** respecto a sus propias fórmulas (FAR = FP/(TN+FP) solo tiene
sentido si FP = normal marcado como ataque).

| Modelo | Accuracy | FAR | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| J48 | 0,9068 | 0,0397 | 0,6522 | 0,528 | 0,5836 |
| Random Tree | 0,9176 | 0,03 | 0,7283 | 0,5565 | 0,6309 |
| REPTree | 0,9037 | 0,0398 | 0,6417 | 0,5044 | 0,5648 |
| Random Forest | 0,9441 | 0,0359 | 0,7833 | 0,8186 | 0,8005 |
| SVM | 0,931 | 0,016 | 0,92 | 0,93 | 0,93 |
| **MLP** | **0,9501** | **0,0052** | **0,9546** | **0,9451** | **0,9498** |

- Mitigación: con slowhttptest (Slowloris, Slow Headers, RUDY…) "el IPS bloqueó con éxito los ataques
  identificados previamente por el IDS" → los que llegaron a 100 %. **Sin tiempos de detección ni de
  bloqueo, sin tasa de falsos positivos en el banco.**
- Explicación que dan: las capas ocultas del MLP aprovechan rasgos como duración de conexión y huella
  de memoria.
- Fig. 6b apila en una sola barra métricas distintas (exactitud + FAR + precisión + recall + F1).

### Lectura crítica [cálculo nuestro]

1. **Línea base trivial:** responder siempre "legítimo" da **85,7 %** de exactitud. Los árboles
   (90–92 %) apenas la superan y pierden ~la mitad de los ataques (recall 0,50–0,56).
2. **La tabla 4 no cuadra con una matriz binaria.** Con la proporción de la tabla 1 (14,3 % ataques):
   - MLP: recall 0,9451 y FAR 0,0052 implican exactitud ≈ **98,8 %**, no 95,0 %.
   - SVM: recall 0,93 y FAR 0,016 implican ≈ **97,6 %**, no 93,1 %.
   - Árboles y RF sí cuadran aproximadamente (J48 ≈ 89,8 %, RF ≈ 94,3 %).
   → Las métricas probablemente son promedios multiclase (9 clases) o salen de particiones distintas;
   el artículo no lo dice.
3. Se entrena con un dataset de **paquetes de red tradicional** convertido a flujos, pero el IDS
   recibe en vivo **cabeceras de flujos de OpenFlow**; no se reporta exactitud en el banco Mininet.
4. Escalabilidad: cada flujo HTTP sube al controlador (*packet-in*); lo reconocen como trabajo futuro
   ("selective testing").

## 9. Conclusiones y trabajo futuro (§VII, p. 155870)

- Arquitectura modular: se cambia un módulo sin tocar el resto. 95 % de exactitud. Todo lo que el IDS
  identificó se mitigó, en dos topologías. Usaron ONOS por estar en producción (centros de datos).
- Futuro: más DL; **EWMA** y **filtros de Kalman** para decidir cuándo instalar reglas y no bloquear
  legítimos; **prueba selectiva** de flujos IPS → IDS para escalar.

## 10. Comparación con nuestro Capstone (de `proyecto_capstone/`)

| Aspecto | B1 | Capstone del grupo |
|---|---|---|
| Controlador | ONOS | ONOS |
| Dónde se detecta | IDS en otro host (API JSON) | `detector.py` en el NMS, fuera del controlador |
| Qué se mira | Cabeceras de cada flujo HTTP (sube al controlador) | Contadores de flujos OpenFlow: `GET /onos/v1/flows` cada T = 5 s, sin *packet-in* |
| Firma | Aprendida (44 rasgos de flowtbag) | Explícita: muchas conexiones por origen, largas (> D = 20 s) y casi vacías (< 50 B/s) |
| Decisión | Modelo entrenado (MLP) | Umbral explicable, N = 80 flujos lentos por origen (margen 2,3 sobre el legítimo más alto, 34) |
| Mitigación | Probabilística 10 % → 100 %, regla IP + puerto | Bloqueo de una vez: `POST /onos/v1/acl/rules` DENY en el switch de borde; `DELETE` para deshacer |
| Lo que miden | Exactitud de clasificación sobre dataset | Tiempo hasta el bloqueo (**29,5 s**) y falsos positivos en vivo (E4: ningún legítimo bloqueado; usuario lento ≤ 7) |
| Límite compartido | La lista negra también es por IP de origen | Por IP de origen: un ataque distribuido bajo N no lo activa |
