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
- [~] **Resumen de artículos** (≈ 10 min): 3 presentaciones web (B1 Pérez-Díaz, B2 Lukaseder, B3 SDMM) + guiones en `articulos/` (2026-12-03). Falta revisarlas, hacer commit y push en Sup-rYuriNotes y ensayar. Pendiente decidir si se exponen también [1] y [5].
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
- [~] Guion de demo y **ensayo cronometrado** con el entorno recién arrancado — demo técnica ensayada sola el 2026-12-04 (36 s bloqueo, 107 s recuperación); falta ensayar con el grupo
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

- 2026-12-14 — **B1 en profundidad** (el profe pidió *exposición de explicación profunda*). Deck del sitio `/presentations/sdn-lrddos-ml` ampliado de 12 a 23 láminas (pool de hilos, secuencia de los 6 pasos, algoritmos 1–2, matriz de confusión, «la tabla 4 no cuadra»: con su recall y FAR el MLP daría ≈ 98,8 % y no 95 %). Guion de ≈ 20 min y resumen en [`articulos/B1_profunda/`](articulos/B1_profunda/guion.md). Guion en PDF (`B1_profunda/guion.pdf`, 2 págs.). Publicado: Sup-rYuriNotes `973d95e`. **Falta:** ensayo cronometrado.
- 2026-12-11 — **T10 (video por el túnel RSVP-TE) y S1 verificados en vivo.** vid-N → srv-video a 1 Mbit/s con 0 % de pérdida; Tunnel0 *explicit path option 1* por P1 con 1500K reservados. S1 probado: corte de Gi1/0 en PE-Norte → *dynamic path option 2* por PE-Sur, un solo segundo con pérdida (44/103) y trap linkDown en el NMS; restaurado con una reoptimización de los dos túneles a los ~2 min. **Ojo: tras reoptimizar, la etiqueta pasó de 17 a 16** (cambia en cada re-señalización); aviso en `demo_tecnica` y en los guiones. Además, en la demo y en los guiones, los `consola 50xx '…'` se cambiaron por comandos IOS para teclear a mano en la consola de cada nodo (PE-Norte, P1, PE-DC, sw-Sur).

- 2026-12-10 — **Láminas redistribuidas: Gerson se dedica al laboratorio.** Gerson: 1 Portada, 19 Laboratorio en vivo de la Capa 1 (D1–D6 ampliado con `demo_tecnica` T1–T9, ≈ 10 min, narra todo) y 20 Cierre. **Tiaggo:** 2–6 (problema, antecedentes, topología, funciones, GNS3), 15–16 L2, 17 Límites y la conclusión 3 (≈ 7:25). **Juan David:** 7–11 (detector, E1–E5), 12–14 núcleo y SNMPv3, y las conclusiones 1–2 (≈ 7:45). **Si alcanza el tiempo**, después de D6 vienen D7 (Juan David narra, Capa 2: video por el túnel = T10 sin S1) y D8 (Tiaggo narra, Capa 3: A1, A4 y A0 = T11). Gerson teclea en ambas. Se recorta primero D7/D8 y nunca la Capa 1. Actualizados `expo/guion.md`, `guion_completo.typ`/`.pdf` y el deck del sitio (notas «Expone: …» en cada lámina y filas D7–D8 en la lámina 19; **falta push** en Sup-rYuriNotes).
- 2026-12-10 — **`ataque` con latido en pantalla (arregla la confusión de T5).** Antes se lanzaba en 2.º plano y redirigido, así que no se veía nada. Ahora `gns3/capstone-host/ataque` corre slowhttptest en 2.º plano (salida detallada a `/root/ataques/ultimo.out`) y un bucle imprime cada 5 s: segundos transcurridos, **conexiones abiertas medidas con `ss`** (inmediato; la salida de slowhttptest va con búfer y no sirve en vivo) y el estado del servicio. Corre hasta **Ctrl+C** (default `DURACION=1800`): trap limpio que para slowhttptest y mensaje final que distingue «detenido a los Xs» de «duración cumplida». Sigue matable con `pkill slowhttptest` y respeta `DURACION`/args, así que `correr.sh` (E1–E5) no se rompe. Demo T5 cambiada: se abre la **consola de atk-N** (doble clic) y se corre `ataque` en primera plana, a la vista; VM-1 queda libre para T6–T8. T4/T8/T9 y el `.typ`/`.pdf` de `demo_tecnica` actualizados (T8 lee `ultimo.out`). **Imagen reconstruida** en la VM y `ataque` copiado en caliente al atk-N que corre. Probado: latido real (0→N conexiones, servicio NO bajo carga) y ambos finales. **Ojo:** encadenar pruebas llegó a disparar el bloqueo (N=80); tras validar se limpió (ACL vacía, detector reiniciado, usu-N1→web-1 200).
- 2026-12-09 — **Todo lo de Chawan y la portada, en el build.** Dockerfile: `xz-utils` + Chawan 0.5.4 descargado con versión fija y **sha256 verificado** (`ARG CHAWAN_VERSION/CHAWAN_SHA256`), instalado en `/usr/local/{bin,libexec}`; configuración `gns3/capstone-host/chawan.toml` → `/etc/chawan/config.toml` con `ENV CHA_DIR=/etc/chawan` (256 colores, meta-refresh, JS solo para 172.20.100.10/11 y localhost). `web.sh` activa SSI y llama a `web_portada.py` (portada + `/ping.txt`). README: paso 1 con `docker build -t capstone-host:1.1 .` y sección «Ver la web desde la consola de los hosts». **Imagen reconstruida en la VM** (251 MB; la anterior quedó como `capstone-host:1.1-antes-chawan` para volver atrás con `docker tag`) y probada en un contenedor desechable con `ROL=web`: portada 200, `/ping.txt` y monitor con JS en Chawan OK. Los nodos que corren siguen con la imagen vieja más lo aplicado en caliente (en web-1 y usu-N1 la config de Chawan está en `/root/.config/chawan`, mismo contenido); al recrearse toman la nueva y todos los hosts traen `cha`.
- 2026-12-09 — **Monitor en vivo en la portada** (JS dentro de `web_portada.py` + `/ping.txt`): pide `/ping.txt` de a una petición cada 1 s con timeout de 10 s y muestra estado (verde OK / ámbar con contador de ms mientras espera / rojo timeout o error), peticiones, mín/prom/máx y un historial de 40 bloques de color. En Chawan, JS activado solo para `172.20.100.10/11` y localhost (`[siteconf.capstone-web] scripting = true` en `/root/.config/chawan/config.toml` de usu-N1 y web-1). Probado desde usu-N1: ~97–132 ms. **Falta ver en el ensayo el camino de timeout** (solo se da con el ataque). Para el detector no es tráfico lento (conexiones de ms con respuesta). La portada pasó de 57 B a 7,2 KB: la latencia de línea base de los abonados en Grafana puede subir unos ms frente a los resultados del informe.
- 2026-12-09 — **Portada nueva de web-1/web-2** (`gns3/capstone-host/roles/web_portada.py`, la llama `web.sh`): HTML + CSS sin JS, ~3,7 KB, estructura de web clásica en fondo blanco (cabecera azul en web-1 y violeta en web-2, menú, aviso de estado, contenido + barra lateral, pie), probada en Chawan con colores (primera versión oscura tipo consola descartada). **SSI** (`mod_include` + `conf capstone-ssi`) para mostrar en cada petición la IP del cliente, su zona (Norte/Sur/DC por `-R` de la IP) y el camino por la red; ficha con `Timeout`/workers/reqtimeout leídos del servidor y pasos de la demo. Aplicada **en caliente** (docker cp + `apache2ctl graceful`; web-1 sigue con Timeout 20); copia de la vieja en `/root/index.html.orig`. Después quedó en la imagen (ver la entrada del build).
- 2026-12-09 — **Chawan 0.5.4 (navegador TUI) en web-1 y usu-N1**, sin tocar la imagen: binario oficial `linux-amd64` (4,6 MB comprimido, 14 MB en disco) copiado con `docker cp` a `/root/chawan/` (persiste porque `/root` es persistente) + PATH en `/root/.bashrc` y enlace en `/usr/local/bin/cha` (la consola ya abierta no relee el `.bashrc`; el enlace se pierde si GNS3 recrea el contenedor: volver a crearlo con `ln -sf /root/chawan/target/release/bin/cha /usr/local/bin/cha`). Corre con la glibc 2.31 de Ubuntu 20.04. Uso: `cha "http://localhost/server-status?refresh=2"` (se refresca solo: `meta-refresh = "always"` y `[display] color-mode = "eight-bit"` en `/root/.config/chawan/config.toml`: por la consola telnet de GNS3 la autodetección de color falla y sale en monocromo; ojo, `cha -d` con refresco no termina nunca) (refrescar con `U`, salir con `q`); `cha -d URL` vuelca sin interfaz. No sirve para la GUI de ONOS ni para Grafana (mucho JS): esas, en el navegador de la PC.
- 2026-12-09 — **Deck rehecho en el sitio** (Sup-rYuriNotes): `/presentations/capstone-banda-ancha`, 21 láminas con el motor de decks del sitio (mismo estilo que B1–B3). Gráficas de E2/E4/E4b dibujadas desde `resultados/*.csv` (`data.ts`), topología, lazo del detector, TE, S1 y A0 en SVG; títulos como afirmaciones con número, sin metalenguaje de «lo que se pide». Sin nombres de integrantes (sitio público). `expo/guion.md` renumerado y reordenado a las 21 láminas (topología antes de funciones, límites antes de conclusiones, nueva lámina 10 «lo que ve el abonado»). `guion_completo.typ/.pdf` regenerado con el mismo orden (3 págs.). Arreglo del motor para celular en `3ec2768`. Publicado en main de Sup-rYuriNotes (`de7e401`).

- 2026-12-08 — **Demo técnica ampliada probada en vivo** → `expo/demo_tecnica.md` + `demo_tecnica.pdf`, con pcaps de respaldo en `expo/pcap/`. Recorre la configuración de OVS, ONOS y web-1, los scripts, Wireshark (Slowloris en el cable, FLOW_MOD DENY de prioridad 30000 en el canal OpenFlow, SYN sin SYN,ACK), vid-N por RSVP-TE con etiqueta 17 y corte S1, y atk-L2 (A1, A4 y A0 frenados). Resultados: bloqueo a los **28 s** (317 lentas) y HTTP 200 a los ~85 s del bloqueo; S1 con ~0,5 s de pérdida. Trampa: `te.sh` y `s1.sh` matan el rol de video de vid-N, así que en vivo se usan los comandos sueltos. Laboratorio limpio: ACL vacías, sin capturas y túneles en la *path option 1*.

- 2026-12-08 — **Íconos personalizados en los 20 equipos** (estilo de la tarea de ONOS): originales en `gns3/iconos_originales/`, prompts en `gns3/iconos_prompts.md` y `python gns3/iconos.py` para reducir, subir como `cap_*.png`, asignar manteniendo el centro y re-rotular. Un PNG de 1024 px sin reducir sale gigante en el lienzo. Laboratorio encendido el 2026-12-07 para el ensayo; checklist del §0 en verde y web-1 con `Timeout 20`.

- 2026-12-05 — Acceso sin VPN desde la universidad: la VM 110 tiene una 2.ª tarjeta en la LAN BIB (**172.16.160.127**, GNS3 en el puerto 80 con usuario y contraseña, ONOS :8181, Grafana :3000, SSH bloqueado en esa interfaz; detalle y cómo quitarlo en `privado/INFRA.md` §2.4). Laboratorio apagado ordenadamente (`build_project.py apagar`, startup = running en los 4 routers) y **VM apagada** (`qm shutdown 110`). Al volver a encenderla: `qm start 110` → `build_project.py arrancar` → `Timeout 20` en web-1.

- 2026-12-04 — **Entorno levantado y ensayado para la demo.** VM 110 encendida (`qm start 110`), `build_project.py arrancar`: 22 nodos en verde, ningún Docker sin interfaces, ONOS con fwd/acl/openflow ACTIVE (3 devices, 9 hosts), `is_connected: true` en acc-N/dc-1/dc-2, 14/14 targets de Prometheus en `up`, detector `MODO=bloquear N=80`, web-1 con `Timeout 20`, Grafana y ONOS GUI accesibles por la VPN. **Ensayo D1–D6:** caída a los 20 s (HTTP 000), bloqueo de 172.20.1.66 a los **36 s** (316 lentas), recuperación a los **107 s**, DELETE de la ACL → reglas vacías. **La VM quedó encendida** (18 GB del Proxmox de producción): apagar con `build_project.py apagar` + `ssh bib-jump qm shutdown 110` si la expo no es pronto. Antes de exponer, repetir solo el paso 5 del guion (interfaces Docker).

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
