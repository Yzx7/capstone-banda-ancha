# Red de banda ancha híbrida MPLS + SDN con defensa automática ante DoS lentos

Proyecto integrador (Capstone) del curso **Redes de Banda Ancha** — Escuela de Ingeniería de
Telecomunicaciones, FIEE-UNMSM, 2026-II.

Un ataque **Slowloris** abre cientos de conexiones HTTP y las mantiene vivas mandando una
cabecera cada pocos segundos. Consume tan poco ancho de banda (≈ 33 kbit/s en nuestras
pruebas) que un monitoreo por volumen no lo ve, pero agota los *workers* del servidor web y
deja sin servicio a los usuarios legítimos.

Este proyecto lo **detecta y lo bloquea solo**, desde el controlador SDN: ONOS ve cada
conexión como un flujo OpenFlow, un detector busca la firma *low-and-slow* (muchas
conexiones de un mismo origen, viejas y que siguen goteando bytes) y, al encontrarla, pide a
ONOS una regla de descarte en el switch de borde del atacante. Todo corre sobre una red de
operador emulada en GNS3: núcleo **MPLS con RSVP-TE**, acceso y centro de datos **SDN**,
una zona **L2 legada** y gestión **fuera de banda** con Prometheus, Grafana y SNMPv3.

![Topología en GNS3](informe_instalacion/capturas_doc/40_gns3_topologia_capstone_hibrida.png)

## Arquitectura

| Plano | Qué hay | Tecnología |
|---|---|---|
| Núcleo | Anillo de 4 routers (PE-Norte, P1, PE-DC, PE-Sur) | Cisco C7200 · OSPF · MPLS LDP · RSVP-TE |
| Zona Norte y centro de datos | 3 switches controlados por ONOS, usuarios, atacante, servidores web y de video | Open vSwitch · OpenFlow 1.3 · ONOS 2.7.0 |
| Zona Sur | Acceso L2 tradicional (a auditar) | IOSvL2 |
| Gestión (132.1.2.0/24) | ONOS y el NMS, aislados del plano de datos por ACL | Prometheus · Grafana · blackbox · snmp_exporter · snmptrapd |

El detector (`nms/detector/detector.py`) consulta `GET /onos/v1/flows` cada 5 s y marca como
lento un flujo hacia TCP/80 que **sigue vivo** (creció en los últimos 25 s), cuyo **último
incremento tiene ≥ 20 s**, con **< 50 B/s** de tasa y **< 2000 B** de respuesta. Si un origen
acumula **≥ 80** flujos así, lo bloquea con la app ACL de ONOS
(`POST /onos/v1/acl/rules`). Expone métricas a Prometheus y deja un registro JSON de cada
decisión.

## Resultados

**Defensa ante DoS lento (Capa 1)** — Slowloris de 400 conexiones contra `web-1`:

| Experimento | Resultado |
|---|---|
| E1 · línea base | Sin falsos positivos con tráfico normal |
| E2 · ataque sin defensa | `web-1` deja de responder: *timeouts* de 10 s en todos los usuarios |
| E4 · ataque con bloqueo | Atacante bloqueado a los **29,5 s**, sin falsos positivos |
| E4b · ídem con `Timeout 20` en Apache | Recuperación en ~92 s (frente a ~200 s con `Timeout 60`) |
| E5 · barrido de umbrales | Punto de operación **N = 80, D = 20 s, T = 5 s** (bajo ataque, un cliente legítimo llega a 34 conexiones «lentas» por reintentos) |

Hallazgo: tras el bloqueo, la recuperación la fija el servidor, no la red —
≈ techo(conexiones / *workers*) × `Timeout` de Apache.

![Impacto del ataque y efecto del bloqueo](informe_instalacion/capturas_doc/41_grafica_impacto_e2_e4_e4b.png)

**Ingeniería de tráfico y gestión (Capa 2)** — video UDP de 1 Mbit/s:

| Experimento | Resultado |
|---|---|
| T1 · sin TE, compartiendo un tramo de 2 Mbit/s con 3 Mbit/s de carga | **48 % de pérdida** |
| T2 · con túnel RSVP-TE (1,5 Mbit/s reservados, ruta explícita) | **0 % de pérdida**, jitter 2,4–4,0 ms |
| S1 · caída de un enlace bajo el túnel | Trap SNMPv3 `linkDown` en el NMS; el túnel se desvía solo; ~0,5 s de corte (0,85 % de pérdida) |

Los datos crudos están en [`resultados/`](resultados/).

## Estado

| Capa | Contenido | Estado |
|---|---|---|
| 0 | Base: red de gestión, imágenes y plantillas GNS3 | ✅ |
| 1 | Núcleo IP + SDN + detección y mitigación de DoS (E1–E5) | ✅ |
| 2 | MPLS LDP + RSVP-TE + SNMPv3 con traps (T1, T2, S1) | ✅ |
| 3 | Zona Sur L2 endurecida y auditada con ataques reales | En curso |

El plan completo, el direccionamiento y la configuración por equipo están en [`PLAN.md`](PLAN.md).

## Estructura del repositorio

```
informes/                informes en PDF: avance 01, informe final y guía de instalación
gns3/                    topología como código
  crear_plantillas.py    plantillas GNS3 por API (se ejecuta en la GNS3 VM)
  build_project.py       crea, arranca y configura el proyecto (crear|arrancar|sdn|capa2|estado)
  rotular.py             rótulos de direcciones, costos OSPF y túneles en el lienzo
  capstone-host/         imagen Docker de los hosts (Apache, slowhttptest, iperf3…) y sus roles
  nms-seed/              cloud-init del NMS (Ubuntu 22.04)
  vm/                    servicios de la GNS3 VM (NAT de gestión, publicación de las GUI)
nms/                     Prometheus, Grafana, detector, SNMP y scripts de experimentos
resultados/              CSV/logs de los experimentos y generador de gráficas
informe_instalacion/     guía paso a paso: capturas crudas, anotadas y generador del .docx
avance_01/               primer avance del proyecto (Markdown + bibliografía)
figuras/                 diagrama de la topología final
tools/                   captura de consolas a PNG, cliente de consola telnet, utilidades
```

## Cómo reproducirlo

**Requisitos:** GNS3 2.2.58 con una GNS3 VM con KVM (≈ 18 GB de RAM para los 22 nodos),
Python 3 con `requests` en la PC, y las imágenes Cisco
`c7200-adventerprisek9-mz.124-24.T5` e `vios_l2-adventerprisek9-m.03.2017` (**no se
incluyen**: requieren licencia).

1. **Plantillas** — en la GNS3 VM: construir `gns3/capstone-host/` con
   `docker build -t capstone-host:1.1 .` (necesita Internet: apt y la descarga de Chawan) y
   ejecutar `python3 crear_plantillas.py`. Instalar la red de gestión con `gns3/vm/`
   (puente `br-mgmt` 132.1.2.254/24 + NAT).
2. **Topología** — desde la PC, con `API` apuntando al servidor GNS3:
   ```
   python gns3/build_project.py crear      # nodos, enlaces y startup-config (CAPA = 2)
   python gns3/build_project.py arrancar
   python gns3/build_project.py sdn        # OVS → ONOS y reenvío por conexión
   ```
3. **NMS** — `bash nms/desplegar.sh` (Prometheus, Grafana, detector, SNMP).
4. **Experimentos** — en la GNS3 VM: `correr.sh E4 bloquear 240` (DoS), `te.sh T1|T2` y
   `s1.sh` (Capa 2).

### Ver la web desde la consola de los hosts

La imagen `capstone-host` trae **Chawan 0.5.4**, un navegador web de terminal que dibuja
HTML, CSS y JavaScript. Su configuración (`gns3/capstone-host/chawan.toml`, en
`/etc/chawan` con `CHA_DIR`) fuerza 256 colores, porque la consola telnet de GNS3 no deja
detectarlos, sigue el refresco automático y activa JS solo para web-1 y web-2.

```
cha http://172.20.100.10/                         # portada de web-1 con el monitor en vivo
cha "http://localhost/server-status?refresh=2"    # en web-1/web-2: workers de Apache cada 2 s
```

En Chawan, `U` recarga y `q` sale. La portada la genera `roles/web_portada.py`, que se
ejecuta al arrancar con `ROL=web`. Por SSI muestra la IP del cliente, su zona y el camino
por la red. El **monitor en vivo** pide `/ping.txt` cada 1 s con timeout de 10 s: verde si
responde, ámbar con el contador en ms mientras espera y rojo si hay timeout. Los abonados
simulados (`usuario.py`) piden solo `/` y no ejecutan el JS.

La guía de instalación con cada paso y su captura se genera con
`python informe_instalacion/guia_capstone.py`. En PDF están la
[guía de instalación](informes/guia_instalacion.pdf), el
[informe final](informes/informe_final.pdf) y el [avance 01](informes/avance_01.pdf), con la
portada sin datos personales (`python tools/informes_publicos.py`).

> La URL del servidor GNS3 se toma de la variable `GNS3_API` (o de `privado/entorno.json`,
> fuera del repo); la IP de la VPN de `gns3/vm/` es un ejemplo. Las contraseñas del repo son
> de laboratorio aislado.

## Referencias principales

- *Low-and-Slow DDoS Detection Using Traffic Flow Analysis* — base de la firma por flujos.
- *Minimal Overhead Modelling of Slow DoS Attack Detection for Resource-Constrained IoT
  Networks* — justifica umbrales simples en lugar de *machine learning*.

Bibliografía completa con DOI en [`avance_01/bib.bib`](avance_01/bib.bib).

## Autores

- **Gerson** ([@Yzx7](https://github.com/Yzx7)) — estudiante de Ingeniería de Telecomunicaciones, UNMSM.
- **Claude** (Anthropic) — diseño, código y documentación junto con Gerson.
