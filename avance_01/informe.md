---
lang: es-PE
---

# Problema

El punto de partida del proyecto es el escenario SDN que el grupo montó para la última tarea del curso, siguiendo la guía del docente [@diaz2025sdn]. Ese escenario corre en GNS3 y está formado por un controlador ONOS 2.7.0 y tres Open vSwitch con OpenFlow 1.3 conectados en triángulo. Los switches se gestionan por una red de control propia (132.1.2.0/24) y dan servicio a tres hosts Ubuntu Server en el plano de datos (15.5.5.0/24). El escenario ya funciona y es resiliente: cuando se corta un enlace, ONOS reencamina el tráfico por el tercer switch en unos 8 s (Figura 1).

![Figura 1. Escenario base en GNS3: ONOS, tres Open vSwitch en triángulo y tres hosts.](figuras/escenario_base_gns3.png){width=72%}

Al revisar ese escenario con la lupa del Capstone (*una red de banda ancha segura, gestionada y automatizada*), aparecen brechas que se agrupan en tres tipos.

**Brechas de seguridad.** La red reenvía cualquier tráfico que el módulo de reenvío reactivo (`fwd`) acepte y no tiene ningún mecanismo de defensa. En particular, no resiste un **ataque de denegación de servicio lento** (*slow DoS* o *low-and-slow*). En este tipo de ataque, el atacante abre cientos de conexiones HTTP y las mantiene vivas enviando cabeceras incompletas cada pocos segundos, hasta agotar los procesos del servidor web [@reed2025]. Un servidor Apache con su configuración de fábrica atiende como máximo 150 conexiones simultáneas (`MaxRequestWorkers`), así que unos pocos kilobits por segundo bastan para dejar fuera a los clientes legítimos.

**Brechas de visibilidad.** El controlador ve cada flujo de la red, pero esa información no se aprovecha:

- `fwd` crea por defecto un flujo por par de direcciones MAC, así que las conexiones TCP individuales no se distinguen.
- La interfaz web de ONOS muestra solo el estado del momento y no guarda historial.
- Un monitoreo que mide el caudal por puerto (8·Δbytes/Δt) **no distingue un ataque lento de un cliente normal**, porque el ataque casi no consume ancho de banda [@rahman2026].

**Brechas de automatización.** Aunque alguien detectara el ataque mirando la red, la respuesta sería manual: entrar a la CLI de ONOS e instalar una regla. Mientras tanto, el servicio está caído. Una red SDN tiene justamente lo necesario para automatizar esa respuesta (una vista global y una API para programar los switches), pero el escenario actual no lo usa.

# Justificación técnica

La arquitectura SDN separa el plano de control del plano de datos. El controlador mantiene una vista global de la red y la expone a las aplicaciones por una interfaz *northbound* [@rfc7426]. ONOS se diseñó como sistema operativo de red para operadores e implementa esa interfaz como una API REST [@berde2014]. El proyecto usa esa API de dos maneras: para **leer** las estadísticas de los flujos (`GET /onos/v1/flows`) y para **escribir** reglas de bloqueo con la aplicación ACL (`POST /onos/v1/acl/rules`) [@onosrest].

Cada entrada de flujo de OpenFlow 1.3 lleva sus propios contadores de paquetes y bytes y su tiempo de vida [@of13]. Open vSwitch los mantiene por entrada y el controlador los consulta periódicamente [@pfaff2015]. Si `fwd` se configura para distinguir direcciones IP y puertos TCP (`matchIpv4Address` y `matchTcpUdpPorts`), cada conexión HTTP pasa a ser un flujo propio. Así se obtienen, sin capturar paquetes ni instalar agentes en los hosts, las tres magnitudes que delatan un ataque lento:

- el número de conexiones simultáneas desde una misma IP de origen hacia el puerto 80;
- la duración de esas conexiones;
- los bytes por segundo de cada una.

Un ataque Slowloris se ve como **muchas conexiones largas y casi vacías desde un mismo origen**. Un cliente normal, en cambio, abre pocas conexiones, transfiere la página y cierra.

Para bloquear basta una entrada de flujo de prioridad alta, sin instrucciones, que coincida con la IP del atacante: en OpenFlow, una entrada sin acciones descarta los paquetes [@of13]. Si la regla se instala en el switch de borde del atacante, el tráfico malicioso se descarta **antes de entrar al núcleo de la red**, sin tocar el servidor.

# Justificación científica

Los ataques lentos son difíciles de detectar precisamente porque su tasa de tráfico se parece a la de un usuario legítimo. Por eso los sistemas basados en firmas o en umbrales de volumen no los capturan [@rahman2026]. Rahman et al. [-@rahman2026] proponen describir cada flujo con características temporales (duración, tiempo entre paquetes, tiempo de inactividad) y de tasa. Con un clasificador XGBoost entrenado sobre el conjunto CIC-DDoS2019, reportan una tasa de detección del 99,98 %. Reed et al. [-@reed2025] muestran que no hace falta un modelo pesado: con solo dos atributos (longitud del paquete y tiempo entre llegadas) y un árbol de decisión liviano superan el 96 % de precisión. Su banco de pruebas es, además, muy parecido al nuestro: Apache 2.4 sobre Ubuntu Server 20.04 con `MaxRequestWorkers` = 150. También advierten de un riesgo: los **nodos lentos legítimos** (clientes con mucha latencia) se parecen al atacante y degradan la detección si no se modelan.

Este proyecto lleva esas ideas a un plano distinto. En lugar de un IDS que captura paquetes, **el detector es una aplicación del controlador SDN** que lee los contadores que los switches ya mantienen. Las preguntas que se pondrán a prueba son tres:

1. ¿Bastan las estadísticas de flujo de OpenFlow para separar un ataque lento de un cliente legítimo, incluido un cliente lento?
2. ¿Cuánto tarda el ciclo completo, desde que empieza el ataque hasta que el servicio se recupera?
3. ¿Cómo influye el intervalo de sondeo del controlador en ese tiempo y en la carga de consultas?

La tercera pregunta es un compromiso conocido en el monitoreo de redes SDN: sondear más seguido detecta antes, pero carga más al controlador.

El trabajo se apoya también en dos referencias de contexto:

- Ascencio Villagra et al. [-@ascencio2026] emulan en GNS3 una red SDN con Open vSwitch y programan su calidad de servicio por la API del controlador. Muestran que ese entorno de emulación basta para medir latencia, *jitter* y resiliencia de forma reproducible.
- Alotaibi [-@alotaibi2025] detalla cómo integrar ONOS con una topología emulada, que es la base de nuestro escenario.

# Justificación operativa

En una red de banda ancha real, el operador no puede tener a alguien mirando la consola del controlador todo el tiempo. La defensa tiene que ser automática y dejar evidencia de lo que hizo.

**Defensa automática.** El detector corre como un servicio aparte, consulta a ONOS cada pocos segundos y, cuando un origen cumple la firma del ataque, instala la regla de bloqueo sin intervención humana. Cada bloqueo queda registrado con su hora, la IP bloqueada y las métricas que lo justificaron. La regla se puede retirar con una sola llamada a la API.

**Evidencia en Prometheus y Grafana.** Prometheus guarda como series de tiempo las métricas del servidor web (procesos ocupados), del cliente legítimo (tiempo de respuesta), de los flujos por origen y del propio detector. Grafana las muestra en un panel que marca el instante del bloqueo. Así se puede comprobar, con datos y no solo con la vista del momento, que el servicio cayó durante el ataque y se recuperó después de la mitigación.

**Ventajas frente a la alternativa del servidor.** La alternativa habitual es endurecer el servidor, por ejemplo con el módulo `mod_reqtimeout` de Apache, que corta las peticiones demasiado lentas [@apachereqtimeout]. Esa defensa es útil, pero tiene dos límites:

- protege solo al servidor que la tiene configurada;
- también corta a los clientes legítimos lentos.

La defensa en el controlador protege a todos los servidores de la red a la vez, frena el ataque en el borde y deja la decisión en un único punto con visión global. Las dos defensas no se excluyen, y el proyecto las comparará.

Todo el entorno se construye con software libre sobre las mismas máquinas virtuales del curso, así que es replicable y se puede demostrar en vivo en clase.

# Objetivo y alcance

**Objetivo general.** Implementar, sobre una red SDN con ONOS y Open vSwitch emulada en GNS3, un mecanismo que detecte automáticamente ataques de denegación de servicio lentos a partir de las estadísticas de flujo de OpenFlow y los mitigue instalando reglas de bloqueo desde el controlador. El servicio y la respuesta se monitorean en Prometheus y Grafana.

**Objetivos específicos.**

1. Extender el escenario en triángulo con un servidor web Apache (víctima), un cliente legítimo, un atacante con `slowhttptest` [@slowhttptest] y una estación de monitoreo con Prometheus y Grafana.
2. Configurar ONOS para que cada conexión TCP sea un flujo visible y caracterizar por flujo el tráfico normal y el de ataque.
3. Desarrollar un detector que consulte la API REST de ONOS, aplique la firma del ataque lento y bloquee al atacante con la aplicación ACL.
4. Medir el tiempo de detección, el tiempo de recuperación del servicio y la tasa de falsos positivos, y compararlos con un monitoreo volumétrico y con la defensa en el servidor.

La Figura 2 resume la arquitectura propuesta y el lazo de detección y mitigación.

![Figura 2. Arquitectura propuesta: el detector lee los flujos de ONOS (①), ordena el bloqueo por la aplicación ACL (②) y ONOS instala la regla de descarte en el switch de borde del atacante (③).](figuras/arquitectura_propuesta.png){width=92%}

La evaluación se hará con cinco experimentos (Tabla 1).

: Tabla 1. Experimentos planificados.

| Exp. | Escenario | Qué se mide |
|------|-----------|-------------|
| E1 | Línea base: solo tráfico legítimo | Tiempo de respuesta del cliente, procesos ocupados de Apache y perfil de los flujos normales |
| E2 | Ataque Slowloris sin defensa | Tiempo hasta la denegación de servicio, caudal del atacante y si un umbral volumétrico (8·Δbytes/Δt) lo detecta |
| E3 | Ataque con el detector activo | Tiempo desde el inicio del ataque hasta la detección |
| E4 | Mitigación automática | Tiempo hasta que se instala la regla y hasta que el servicio se recupera; tráfico legítimo durante el ataque |
| E5 | Cliente legítimo lento + variación de umbrales y del intervalo de sondeo | Falsos positivos y compromiso entre la rapidez de detección y la carga de consultas a ONOS |

**Fuera del alcance.**

- Equipos físicos y clústeres de ONOS.
- Ataques volumétricos (inundaciones SYN o UDP), que ya se detectan bien con umbrales de caudal.
- Ataques distribuidos desde muchos orígenes. El diseño es por IP de origen; su extensión a muchos orígenes queda como trabajo futuro.
- Clasificadores entrenados con aprendizaje automático. Se usarán umbrales explicables, calibrados con E1 y E5, en la línea de los modelos livianos de Reed et al. [-@reed2025].

Todo se ejecuta en un entorno virtual aislado.

# Estado actual y cronograma

**Ya implementado y verificado:**

- El escenario base: ONOS 2.7.0 en estado READY, tres Open vSwitch conectados con OpenFlow 1.3, conectividad entre los tres hosts sin pérdida y reconvergencia ante el corte de un enlace en unos 8 s (Figura 3).
- Un respaldo completo del escenario para restaurarlo antes de cada prueba.

![Figura 3. Vista de topología de ONOS con los tres switches, los seis enlaces unidireccionales y los tres hosts.](figuras/escenario_base_onos.png){width=72%}

: Tabla 2. Cronograma hasta la sustentación.

| Fechas | Actividad | Entregable |
|--------|-----------|------------|
| 26–27 nov | Planteamiento del proyecto y revisión de artículos | Este avance y resumen de artículos |
| 28 nov – 1 dic | Montaje: Apache, atacante, cliente, Prometheus y Grafana; flujos por conexión en ONOS | Informe de instalación |
| 2–4 dic | Experimentos E1–E4 y desarrollo del detector | Segundo avance con resultados |
| 5–9 dic | E5, calibración, informe final, presentación y ensayo de la demostración | Informe final y presentación |
| Semana 16 | Sustentación con demostración en vivo | — |

# Referencias

::: {#refs}
:::
