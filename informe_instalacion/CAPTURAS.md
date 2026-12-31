# Capturas — registro paso a paso (guía de instalación del Capstone)

Mismo criterio que la guía de ONOS (`practicas/tarea_06_SDN_ONOS/CAPTURAS.md`): cada paso
se captura **al ejecutarlo**, con el comando y su resultado, para que se pueda repetir solo
mirando las capturas.

- **Consola** (`.png` + `.txt`): `tools/term.py` ejecuta el comando por SSH y dibuja la salida
  real como una terminal. El `.txt` es el crudo. Rehacer el dibujo: `python term.py NN x --solo-render`.
- **Navegador** (solo `.png`): Chrome por túnel SSH.
- `anotar_capturas.py` → `capturas_doc/` con recuadros rojos (regex por línea en consola,
  cajas en las del navegador). La guía está en `../informes/guia_instalacion.pdf`.

**G** = Gerson (GUI de GNS3 en Windows) · **C** = Claude.

## Capa 0 — 2026-11-30

| # | Archivo | Paso | Quién |
|---|---------|------|-------|
| 01 | `01_proxmox_qm_start_110` | `qm config` (18 GB, balloon 0, cpuunits 50) + `qm start 110` | C |
| 02 | `02_imagenes_c7200_iosvl2_md5` | Imágenes C7200 e IOSvL2 a `/opt/gns3/images`, MD5 = el de la PC | C |
| 03 | `03_netplan_br_mgmt` | `95_capstone_br_mgmt.yaml` + `netplan apply` → br-mgmt 132.1.2.254/24 | C |
| 04 | `04_nat_br_mgmt_systemd` | `capstone-nat.sh` + `capstone-nat.service`: MASQUERADE + DOCKER-USER | C |
| 05 | `05_docker_pull_ovs_onos_ubuntu` | `docker pull` de OVS, ONOS 2.7.0 y ubuntu:20.04 | C |
| 06 | `06_docker_build_capstone_host` | build de `capstone-host:1.0` + versiones (Apache 2.4.41, slowhttptest, scapy) | C |
| 07 | `07_nms_imagen_jammy_y_seed` | imagen cloud 22.04 → 12 GiB + `seed-nms.iso` (xorriso en Alpine) | C |
| 08 | `08_plantillas_api_rest` | `crear_plantillas.py` → 6 plantillas | C |
| 09 | `09_red_gestion_tap_y_pings` | tap del Cloud en br-mgmt + ping a los 6 nodos | C |
| 10 | `10_r_prueba_c7200_internet` | C7200: Gi3/0 up/up + ping 1.1.1.1 | C |
| 11 | `11_sw_prueba_iosvl2_svi` | IOSvL2: SVI Vlan1 + ping al gateway | C |
| 12 | `12_ovs_y_host_docker` | OVS: eth0 fuera de br0 · host: Internet | C |
| 13 | `13_onos_docker_ready_apps` | ONOS READY + apps activas (REST) | C |
| 14 | `14_nms_cloud_init_docker` | NMS: cloud-init done en 73 s, Docker 29 + compose 2.40 | C |
| 15 | `15_onos_activar_gui` | **Incidencia** GUI 404 → activar `org.onosproject.gui` | C |
| 16 | `16_onos_gui_login_tunel_ssh` | GUI por túnel `ssh -L 8181:132.1.2.1:8181` | C |
| 17 | `17_onos_gui_topologia_vacia` | GUI sin dispositivos | C |
| 18 | `18_ovs_conectado_a_onos_openflow` | OVS → ONOS por gestión: `is_connected: true`, OF_13 | C |
| 19 | `19_onos_gui_1_device_ovs_prueba` | GUI con 1 device y 4 flujos | C |
| 20 | `20_gns3_topologia_capa0_prueba` | GUI de GNS3 con `Capa0-Prueba` | **G** |

Incidencias sin captura: plantillas QEMU sin `platform: x86_64` (error `qemu-system-None`);
el proyecto se cerró solo al cerrar la web-ui (`auto_close`) — se recreó la condición y ONOS
volvió a READY sin bloqueo de almacenamiento (`docker stop` es limpio).

## Capa 1 — 2026-11-30 (proyecto `Capstone-Hibrida`, 03719018…)

| # | Archivo | Paso | Quién |
|---|---------|------|-------|
| 21 | `21_capstone_host_1_1_roles` | imagen 1.1: roles usuario/lento/video-cli + `ataque` + prometheus_client | C |
| 22 | `22_nucleo_ospf_pe_norte` | PE-Norte: OSPF FULL con P1 y PE-Sur, ECMP al DC | C |
| 23 | `23_onos_3_switches_links` | ONOS: acc-N, dc-1, dc-2 + 4 enlaces dirigidos | C |
| 24 | `24_ping_traceroute_entre_zonas` | traceroute N→DC por P1 + pings Sur→DC y video | C |
| 25 | `25_acl_protege_gestion` | atk-N no llega a 132.1.2.0/24; contadores de la ACL | C |
| 26 | `26_fwd_flujo_por_conexion_y_acl_manual` | flujos por conexión en dc-1 + bloqueo manual ACL en acc-N | C |
| 27 | `27_nms_stack_y_targets` | compose + apache-status + detector; 9 targets `up` | C |
| 29 | `29_e1_linea_base` | E1 | C |
| 30 | `30_e2_ataque_sin_defensa` | E2 + evento `detectado_sin_bloqueo` a los 30 s (E3) | C |
| 31 | `31_e2_tcp_web1_y_caudal_atacante` | `ss` en web-1 (411 conexiones) + parámetros del ataque | C |
| 32 | `32_e4_ataque_con_bloqueo` | E4: bloqueo a los 29,5 s y recuperación por escalones | C |
| 33 | `33_e5_barrido_umbrales` | `replay.py`: barrido N/D/T | C |
| 40 | `40_gns3_topologia_capstone_hibrida` | GUI de GNS3 con `Capstone-Hibrida` rotulado | **G** |
| 41 | `41_grafica_impacto_e2_e4_e4b` | gráfica (resultados/graficas.py) | C |
| 42 | `42_grafica_detector_e2` | gráfica (resultados/graficas.py) | C |
| 28 | `28_gui_publicadas_en_vpn` | socat `capstone-gui@{grafana,onos}` en la IP de la VPN, :3000/:8181 (IP anonimizada como 10.99.0.8) | C |
| 43 | `43_onos_gui_topologia_capa1` | GUI de ONOS (VPN): 3 switches, 10 hosts, 2 islas | C |
| 44 | `44_grafana_tablero_capstone` | Grafana, ventana E2–E4b (fila servicio) | C |
| 45 | `45_grafana_fila_detector` | Grafana, fila del detector | C |

Datos crudos de los experimentos en `../resultados/` (CSV, marcas, eventos, logs).

## Capa 2 — 2026-11-30 (MPLS, RSVP-TE, SNMPv3)

| # | Archivo | Paso | Quién |
|---|---------|------|-------|
| 50 | `50_mpls_ldp_vecinos_y_lfib` | PE-Norte: MPLS en el anillo, LDP Oper con P1 y PE-Sur, LFIB (/32 del video por [T]) | C |
| 51 | `51_ospf_costos_y_traceroute_etiquetas` | costos 5/10, ruta al DC por PE-Sur, traceroute con etiqueta 22 | C |
| 52 | `52_shaping_tramo_estrecho` | PE-DC Gi2/0: `ESTRECHO-2M` (shape 2 Mbit/s) | C |
| 53 | `53_tuneles_rsvp_te` | Tunnel0/1 up/up por P1, *shortest unconstrained path* por PE-Sur, RSVP 1500K | C |
| 54 | `54_traceroute_video_vs_resto` | web por PE-Sur vs video por P1 | C |
| 55 | `55_snmpv3_routers_y_exporter` | usuario v3 SHA/AES128, snmpget ok/clave mala, 4 routers `up` | C |
| 57 | `57_t1_video_sin_te` | T1 ×3: pérdida 50,1 / 49,0 / 45,3 % | C |
| 58 | `58_t2_video_con_te` | T2 ×3: pérdida 0 / 0 / 0 % | C |
| 59 | `59_s1_falla_enlace_tunel` | S1: shutdown PE-Norte Gi1/0 → trap linkDown + Tunnel0 a path-option 2 | C |

## Capa 3 — 2026-12-02 (zona Sur L2 auditada)

| # | Archivo | Paso | Quién |
|---|---------|------|-------|
| 70 | `70_sw_sur_vlans_puertos_gestion` | VLAN 10/99/999, estado de puertos, SVI 132.1.2.25 → ping al NMS | C |
| 71 | `71_sw_sur_dai_acl_estatica` | ACL ARP-SUR, DAI activo con ACL estática, confianza por puerto | C |
| 72 | `72_sw_sur_stp_raiz_bpduguard` | raíz 4106, PortFast edge + BPDU Guard, Root Guard, errdisable recovery 30 s | C |
| 73 | `73_sw_sur_port_security_lldp` | port-security restrict + MAC sticky, LLDP Tx/Rx apagado en Gi0/3 | C |
| 74 | `74_a0_a1_gestion_y_arp_spoofing` | A0 ONOS inalcanzable; A1 20/20 ARP falsas descartadas por DAI | C |
| 75 | `75_a3_a4_lldp_y_mac_flooding` | A3 sin vecino falso; A4 3000 violaciones, tabla sin cambios | C |
| 76 | `76_a2_bpdu_guard_y_trap` | A2 err-disabled bpduguard, raíz intacta, trap BLOCK_BPDUGUARD, recuperación | C |
| 77 | `77_sw_sur_snmpv3_prometheus` | snmpget v3 al sw-Sur + 5 targets SNMP `up` | C |
| 40.1 | `40.1_gns3_topologia_capstone_hibrida` | GUI de GNS3 con la topología final rotulada (Capas 1–3) | **G** |

Línea base vs. endurecido: `../resultados/auditoria_l2_{base,endurecido}.md` (salida cruda en los `.log`).
