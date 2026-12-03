# Capstone — DoS lento con SDN — TODO

Sustentación: semana 16 (7–12 dic). Clases jue/vie 14:00 con **asistencia obligatoria**.
Presentación en [README.md](README.md), diseño en [PLAN.md](PLAN.md); lo que pide el docente y los datos del grupo, en `privado/CURSO.md` y `privado/README.md` (fuera del repo).

> Fechas tentativas: el profe no ha fijado cuándo toca cada pieza. Confirmar en clase el
> jue 26-nov y ajustar.

## 🧰 Herramientas

| Herramienta | Versión | Instalación / origen |
|---|---|---|
| GNS3 + GNS3 VM | 2.2.x (la del taller) | ya instalado; todo en compute `vm` |
| ONOS | 2.7.0 | ya instalado en `ONOS-2.7.0-PC-1` (proyecto `Red SDN-ONOS`) |
| Open vSwitch | imagen Docker `OpenvSwitch-Mgmt` | ya en uso (vSW-1/2/3) |
| Hosts | Ubuntu Server 20.04 mínimo | plantilla existente; **no tienen Internet** → NAT temporal para `apt` |
| Apache2 | la de apt de 20.04 (2.4.41) | `sudo apt install apache2` + `a2enmod status` |
| slowhttptest | apt (1.8.x) | `sudo apt install slowhttptest`; alternativa sin instalar: `slowloris.py` |
| Docker + compose | apt | en la VM del NMS |
| Prometheus / Grafana | las del `docker-compose` de la Tarea 04 | reusar `../practicas/tarea_04_NMS/` |
| apache_exporter / blackbox_exporter | imágenes `prom/*` | en el mismo compose |
| Python | 3.8+ con `requests` y `prometheus_client` | para `detector.py` |

## Fase 0 — Definición (25–27 nov)

- [x] Tema elegido por el grupo: opción 1, DoS lento con SDN (2026-11-25)
- [x] Integrantes y reparto anotados en `privado/README.md` (2026-11-26); códigos completos en `privado/integrantes.json` (2026-12-03)
- [ ] Repartir roles y qué expone cada uno
- [ ] Confirmar con el profe (vie 27-nov; el jue 26 no hubo clase por el aniversario de la FIEE) las fechas de: resumen de artículos, avance y sustentación
- [ ] Leer [1] y [5] a fondo: qué *features* de flujo usan, qué umbrales y qué resultados
- [x] Revisado el avance del otro grupo (`.tmp/`, 2026-11-25): estructura Problema → Justif.
      técnica/científica/operativa → Objetivo y alcance con experimentos → Referencias APA.
      Ellos dejan fuera la respuesta automática ante ataques, que es nuestro núcleo.
- [ ] Preguntar al profe si esa estructura es la que pidió para el avance
- [x] **Primer avance redactado (2026-11-25)** → `avance_01/` (Word + PDF, 7 págs.; regenerar con `python diagrama.py && python build_informe.py`). Integrantes completos (2026-12-03); falta revisarlo con el grupo. Con esa estructura: brechas de nuestro escenario
      (sin defensa ante DoS lento, el monitoreo volumétrico no lo ve), experimentos E1–E5
      (línea base · ataque sin defensa · detección · mitigación · calibración de umbrales /
      falsos positivos) y referencias APA ([1], [5], [11], [16] + RFC 7426 + doc de ONOS)
- [ ] **Resumen de artículos** (≈ 10 min): deck corto + guion
- [ ] Decidir si se duplica `Red SDN-ONOS` o se trabaja sobre el original. El original es
      la demo de la última tarea; si se presenta primero, después se puede reusar.
      **Nada de snapshots de GNS3** (llenan C:): respaldo con `rsync` en `/opt/gns3/backups/`.

## Fases 1–2 — Laboratorio por capas (28 nov – 6 dic)

> 🖥️ Todo el detalle está en [`PLAN.md`](PLAN.md) §4. Aquí solo va el resumen.
> El laboratorio corre en la VM `gns3-capstone` (servidor Proxmox remoto), **18 GB, apagada entre sesiones**. Datos reales del servidor en `privado/INFRA.md`.

- [x] F1: VM creada (2026-11-27)
- [x] F2: acceso por VPN y GUI de GNS3 conectada (2026-11-27)
- [x] RAM de la VM subida a 18 GB; topología híbrida aprobada e imagen en `figuras/topologia_final.png` (2026-11-27)
- [x] **Capa 0** — base: br-mgmt + NAT, imágenes, 6 plantillas, `capstone-host`, NMS por cloud-init; verificada con `Capa0-Prueba` (2026-11-30)
- [x] 📸 Captura 20 (Gerson, GUI de GNS3 con `Capa0-Prueba`)
- [x] **Capa 1** — núcleo IP + SDN + defensa contra DoS → E1–E5 hechos (2026-11-30). Resultados en `resultados/` y guía caps. V–VI
- [x] Capturas 43–45: ONOS y Grafana publicados en la VPN (`socat` en la IP de la VPN, :8181 y :3000)
- [x] 📸 Captura 40 (Gerson, 2026-11-30): GUI de GNS3 con `Capstone-Hibrida` → `informe_instalacion/capturas_raw/40_gns3_topologia_capstone_hibrida.png` (versión de la Capa 1, sin los rótulos de las Capas 2–3)
- [x] Topología rotulada (`gns3/rotular.py`, 2026-11-30): prefijos, sufijos por puerto, IP/máscara de hosts, Lo0, DPID, costos OSPF, zonas claras. **Re-correrlo al cambiar costos en la Capa 2.**
- [x] **Capa 2** — MPLS LDP + RSVP-TE + SNMPv3 (traps incluidos) → T1, T2, S1 hechos (2026-11-30). Guía cap. VII (40 págs.)
- [ ] (opcional) Captura de la fila «Núcleo» de Grafana para la guía
- [x] **Capa 3** — zona Sur L2 auditada → A0–A4 (2026-12-02): `build_project.py capa3` + `auditoria_l2.py`; línea base 5/5 vulnerables, endurecido 5/5 frenados; guía cap. VIII
- [ ] Capa 4 (opcional) — Suricata, ataque distribuido, corte durante el ataque
- [ ] Ampliar `avance_01` al alcance híbrido (las cuatro capas del sílabo)

## 📄 Documentación del laboratorio

Guía de instalación paso a paso en [`informe_instalacion/`](informe_instalacion/CAPTURAS.md), con el estilo de la guía de ONOS: capturas de consola con la salida real (`tools/term.py`), recuadros rojos por regex (`anotar_capturas.py`) y el Word (`guia_capstone.py`). **Cada capa nueva = un capítulo más.** Sirve como *informe de instalación* del avance.

## Fase 3 — Entregables finales (5–9 dic)

- [~] Informe final en Word: **borrador completo** (15 págs.) en `informe_final/informe.md` → `python informe_final/build_informe.py` → `privado/entregables/informe_final/` (.docx + .pdf). Falta revisarlo con el grupo y confirmar con el profe la estructura
- [x] Deck HTML + `resumen.md` + `guion.md` + guion en PDF (2026-12-03) → [`expo/`](expo/): 20 diapositivas (19 + anexo de plan B), ≈ 21 min con la demo; regenerar con `python expo/build.py` y `typst compile expo/guion_completo.typ`. Falta ensayarlo con el grupo
- [ ] Guion de demo y **ensayo cronometrado** con el entorno recién arrancado
- [ ] Grabar video de la demo completa como **plan B**
- [ ] Exportar el JSON del dashboard de Grafana al repo

## Fase 4 — Sustentación (sem. 16)

- [ ] Sustentar y hacer la demo en vivo
- [ ] Subir todo al Drive del curso
- [ ] Apagar limpio (`onos-service stop` antes de `poweroff`) y registrar en `../TODO.md`

## ✅ Checklist de demo

- [ ] ONOS en READY, GUI con sesión, apps OpenFlow + fwd + ACL activas
- [ ] `ovs-vsctl show` → `is_connected: true` en los tres vSW
- [ ] Pings entre hosts OK y sin reglas ACL viejas (`GET /onos/v1/acl/rules` vacío)
- [ ] Apache sirviendo y `server-status` con workers libres
- [ ] Prometheus con todos los targets en `up`; dashboard abierto en la ventana de tiempo correcta
- [ ] `detector.py` corriendo y con logs visibles
- [ ] Atacante listo con el comando en el historial
- [ ] Video de plan B a mano

## 📈 Bitácora

- 2026-12-03 — **Exposición final lista** en `expo/`: `resumen.md` (fuente única de datos, todo del informe final), `guion.md` (reparto Gerson 7:30 · Juan David 3:45 · Tiaggo 4:15 + demo D1–D6 de 5 min con comandos, plan B y 17 preguntas probables), `presentacion.html` autocontenido (20 diapositivas, imágenes en base64; `build.py` deja una copia con portada completa solo en `privado/entregables/expo/`) y `guion_completo.pdf` (3 págs., Typst, estilo del Lab 11). Pendientes: ensayo cronometrado, video de plan B y confirmar la explicación del cambio de `Tunnel0` a los 8,1 s en S1.
- 2026-12-03 — Capa 3 subida al repo (`02f345c`). **Borrador del informe final** en `informe_final/` (mismo pipeline que el avance: `avance_01/build_informe.py` ahora acepta `INFORME_TITULO`/`INFORME_PORTADA`/`INFORME_OUT`): resumen, intro + tabla de requisitos del sílabo, marco teórico, diseño, implementación, resultados E1–E5 / T1-T2-S1 / A0–A4 con cálculos resueltos, discusión, conclusiones y trabajo futuro; 11 figuras, 9 tablas, APA. 15 págs. `apagar` ya no confunde el eco del prompt (`R>enable`) con config en caliente. **VM apagada** (proyecto cerrado limpio, `qm shutdown 110`).
- 2026-12-02 — **Capa 3 terminada.** `build_project.py capa3` endurece el sw-Sur (VLAN 10/99/999, DAI con ACL estática, raíz STP 4096, BPDU Guard + Root Guard, port-security sticky restrict, LLDP solo en el uplink, SNMPv3 `…0105`). Auditoría con `auditoria_l2.py` y el nuevo `ataque-l2` (Scapy): **línea base 5/5 vulnerables → endurecido 5/5 frenados**, también tras reiniciar el switch. **Hallazgo A0:** de fábrica el sw-Sur tenía todo en la VLAN 1 con Gi1/0 → la LAN del Sur estaba puenteada con la gestión y atk-L2 llegaba a la API de ONOS (HTTP 200). NMS: sw-Sur en Prometheus y en snmptrapd (BPDU Guard llega como trap de syslog; IOSvL2 no trae storm-control ni traps port-security). Imagen `capstone-host:1.1` reconstruida con `ataque-l2`. Capturas 70–77, guía cap. VIII. **VM encendida.**
- 2026-12-01 — **Persistencia probada con un ciclo completo** (apagado ordenado → cierre del proyecto → reinicio de la GNS3 VM → `arrancar`): routers con startup = running (0 diferencias), OSPF/LDP/Tunnel0-1 por P1, 3 OVS en ONOS con fwd por conexión, NMS con 13 targets `up`, detector `bloquear N=80`, traps llegando, Grafana/ONOS publicados, HTTP de punta a punta OK. Arreglos: `snmptrapd` era «static» y no arrancaba al boot (`systemctl add-wants`, también en `desplegar.sh`); ONOS pierde fwd al recrearse → `arrancar` ahora abre el proyecto, espera a ONOS y reaplica `sdn()`. Nuevo `build_project.py apagar` (verifica startup = running, apaga el NMS por dentro y cierra el proyecto). web-1 volvió a `Timeout 60` (el 20 era en caliente, para E4b).
- 2026-12-01 — Repo **https://github.com/Yzx7/capstone-banda-ancha** (privado; se hará público). Datos personales (nombres completos, códigos), notas del curso y documentos con portada en `privado/` (gitignored; los scripts leen `privado/integrantes.json` vía `tools/integrantes.py` y escriben en `privado/entregables/`). Commits con correo noreply y sin coautor. README reescrito para público. Autores en el README: Gerson y Claude.
- 2026-11-30 — **Capa 2 terminada.** `build_project.py capa2` (en caliente + startup-config; `CAPA = 2`). LDP en el anillo; costos OSPF 5/10 → el IGP va por PE-Sur; tramo PE-Sur↔PE-DC con *shaping* a 2 Mbit/s; Tunnel0/1 RSVP-TE 1,5 Mbit/s con ruta explícita por P1 y /32 del video sin autoroute. **T1** (sin TE, con 3 Mbit/s de carga): pérdida del video 48 % (50,1/49,0/45,3); **T2** (con TE): 0 % ×3. **S1**: shutdown de PE-Norte Gi1/0 → trap linkDown v3 en el NMS, Tunnel0 a la opción dinámica, corte del video ~0,5 s (44 paquetes), vuelve a P1 con `reoptimize`. SNMPv3 authPriv + snmp_exporter (4 routers `up`) + fila «Núcleo» en Grafana. Trampas: iperf3 con la carga antes que el video falla al negociar por el tramo saturado; snmptrapd de Ubuntu (Debian-snmp + socket) no recibía nada. Rótulos con costos y túneles. **VM encendida.**
- 2026-11-30 — **Capa 1 terminada con E1–E5.** Proyecto `Capstone-Hibrida` (22 nodos) por `build_project.py`; OSPF + ACL que aísla la gestión; ONOS con `fwd` por conexión; NMS con Prometheus/Grafana y `detector.py`. Resultados: Slowloris de 400 conexiones (33 kbit/s) tumba web-1 → timeouts de 10 s; el detector lo bloquea a los **29,5 s** en acc-N sin falsos positivos. Hallazgo: la recuperación la fija el `Timeout` de Apache (cola de 400 conexiones para 150 workers): 60 s → ~200 s, 20 s → ~92 s. E5 por *replay* de los flujos grabados: **N = 80** (bajo ataque, las conexiones abortadas de los legítimos llegan a 34 «lentas»). Guía: 29 págs. **VM encendida.**
- 2026-11-30 — **Capa 0 terminada y verificada** en la VM. Imágenes C7200/IOSvL2 subidas, puente `br-mgmt` con NAT persistente, imágenes Docker (OVS, ONOS 2.7.0, `capstone-host` propia con Apache 2.4.41 como el paper [5]), NMS Ubuntu 22.04 que se instala solo por cloud-init y 6 plantillas por la API. Proyecto `Capa0-Prueba`: todo alcanzable, ONOS READY en < 1 min con GUI en la PC por túnel SSH y un OVS conectado por OpenFlow fuera de banda. Guía Word de 18 págs. con 19 capturas en `informe_instalacion/`. Trampas: `platform: x86_64` en plantillas QEMU por API, `auto_close: false` en proyectos y `gui` en `ONOS_APPS`. **La VM quedó encendida.**
- 2026-11-27 — **Topología rediseñada como red híbrida** para cumplir el resultado de la Unidad IV del sílabo: núcleo MPLS/RSVP-TE (anillo de la Tarea 04 con roles PE/P), dominios SDN Norte y DC con ONOS (la defensa DoS no cambia), zona Sur L2 legada y auditada, y gestión fuera de banda con SNMPv3. VM subida a 18 GB y apagada. `PLAN.md` reescrito con direccionamiento completo, 6 capas, experimentos y reparto sugerido. La instalación sigue otro día desde la Capa 0.
- 2026-11-27 — F2: la VM `gns3-capstone` entra a la VPN; la GUI de GNS3 de la PC la usa como servidor remoto (puerto 80). Detalle en `privado/INFRA.md`.
- 2026-11-27 — **VM `gns3-capstone` creada** (GNS3 VM KVM 2.2.58.1, 8 vCPU). Verificados API, KVM anidado, Internet y Docker. Detalle en `privado/INFRA.md`.
- 2026-11-26 — Sin clase por el aniversario de la FIEE. Integrantes confirmados (en `privado/`) y portada del avance actualizada; falta un código.
- 2026-11-25 — Primer avance redactado en `avance_01/` con el formato Word del informe de Microondas (pandoc + portada del Lab 01 de SDR). Sigue la estructura del otro grupo (Problema → justificaciones → objetivo y alcance con E1–E5) más estado y cronograma. Dato clave para el proyecto: el paper [5] usa el mismo banco que el nuestro (Apache 2.4 en Ubuntu Server 20.04, `MaxRequestWorkers` = 150) y advierte de los clientes lentos legítimos como fuente de falsos positivos → E5. Ojo al montar: Ubuntu trae `mod_reqtimeout` activo, que atenúa Slowloris; desactivarlo para el caso sin defensa y compararlo como defensa en el servidor.
- 2026-11-25 — El grupo elige la opción 1. Se abre la carpeta con el diseño: Slowloris contra
  Apache, detección por flujos en ONOS (firma del paper [1]), bloqueo automático por la app
  ACL y evidencia en Grafana, sobre el escenario en triángulo de la última tarea.
