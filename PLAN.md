# PLAN — Capstone: red de banda ancha híbrida MPLS + SDN con defensa automática ante DoS lentos

**Curso:** Redes de Banda Ancha (Díaz Ataucuri)
**Sustentación:** semana 16 (7–12 dic) · **Laboratorio:** VM `gns3-capstone` (GNS3 VM) en un servidor Proxmox, por VPN

> **2026-12-24:** proyecto terminado y VM eliminada. Para rehacerlo: [`REPLICAR.md`](REPLICAR.md).

**Estado (2026-12-02):** Capas 0–3 terminadas (E1–E5, T1/T2, S1, A0–A4); siguen los entregables (Capa 5) y, si sobra tiempo, la Capa 4.

| Fase de infraestructura | Estado |
|---|---|
| F1: crear la VM | ✅ |
| F2: acceso por WireGuard | ✅ |
| RAM de la VM subida a 18 GB | ✅ (la VM quedó **apagada**) |
| Construcción por capas | Empieza en la **Capa 0** |

![Topología final](figuras/topologia_final.png)

---

## 1. Por qué esta topología

El sílabo fija el resultado de la Unidad IV:

> *"Presentación y sustentación del Proyecto Integrador Capstone finalizado, demostrando una
> red de banda ancha **auditada en Capa 2**, **monitoreada con SNMP/IDS**, con **core
> MPLS/RSVP-TE** y **gestionada centralizadamente mediante un controlador SDN**."*

La topología cumple los cuatro puntos con una arquitectura de operador real: **núcleo MPLS**
y **SDN en el acceso y en el centro de datos**. Esto es la "SDN híbrida" del temario de la
semana 13. El aporte propio del grupo es la **detección y mitigación automática de DoS lentos**
desde el controlador.

| Requisito del sílabo | Dónde se cumple | Se reusa de |
|---|---|---|
| Auditada en Capa 2 | Zona Sur: IOSvL2 endurecido + tabla de auditoría con ataques reales | Tareas 01 (ARP), PC01 (LLDP) y 03 (STP) |
| Monitoreada con SNMP | SNMPv3 de los 4 routers y del sw-Sur → Prometheus/Grafana + *traps* | Tarea 04 (NMS) |
| Monitoreada con IDS | `detector.py` (IDS por flujos de OpenFlow) + Suricata opcional | Nuevo |
| Core MPLS/RSVP-TE | Anillo de 4 C7200 con OSPF + LDP + túnel RSVP-TE para el video | Anillo de la Tarea 04 |
| Gestión centralizada por controlador SDN | ONOS maneja los OVS del Norte y del DC: reenvío, ACL y bloqueo | Tarea ONOS |
| *Garantía de QoS* (título del Capstone) | Ancho de banda reservado por RSVP-TE para el video bajo congestión | Nuevo |

## 2. Infraestructura

### 2.1 Servidor y VM

| Parámetro | Valor |
|---|---|
| Hipervisor | Proxmox VE 9 con virtualización anidada (`kvm_intel nested = Y`) |
| VM | GNS3 VM oficial KVM **2.2.58.1** (igual que la GUI de la PC), `gns3-capstone` |
| CPU / RAM | 8 vCPU `host` · **18 GB** fijos, sin *ballooning* |
| Discos | 20 GB (sistema) · 488 GB virtuales (`/opt`: imágenes y proyectos) |
| Red | `eth0` con salida a Internet por NAT · WireGuard hacia la PC |
| Servidor GNS3 | `http://<IP-VPN>:80` (GUI → *Remote server*) |
| SSH | `ssh gns3-capstone` (usuario `gns3`) |

Reglas para no afectar al servidor: RAM fija, `cpuunits 50`, `onboot 0` y **VM apagada
fuera de las sesiones** (detener ONOS antes con `onos-service stop`).

**Red sin DHCP:** la IP se escribe en `/etc/netplan/90_gns3vm_static_netcfg.yaml` dentro
del qcow2, antes de importarlo (`qemu-nbd`).

### 2.3 Acceso a las interfaces web desde la PC

Con 190 ms, un VNC al escritorio resulta lento. La solución:

1. Dentro de la GNS3 VM se crea el puente **`br-mgmt` = 132.1.2.254/24**, con NAT hacia `eth0`.
2. Un nodo **Cloud** de GNS3 conecta ese puente al switch S-MGMT.
3. Así se consigue:
   - **Internet para todo el plano de gestión**, para instalar paquetes e imágenes;
   - **las interfaces web en el navegador de la PC**, por túnel SSH:

```
ssh -N -L 8181:132.1.2.1:8181 -L 3000:132.1.2.5:3000 -L 9090:132.1.2.5:9090 gns3-capstone
#   ONOS → http://localhost:8181/onos/ui    Grafana → http://localhost:3000    Prometheus → :9090
```

## 3. Topología detallada

### 3.1 Planos

| Plano | Red | Qué viaja |
|---|---|---|
| Gestión y control (fuera de banda) | 132.1.2.0/24, switch **S-MGMT** | OpenFlow ONOS ↔ OVS, SNMPv3 NMS ↔ routers/switch, SSH, túneles a las interfaces web |
| Datos | 172.20.0.0/16 repartida por zonas, enrutada por el núcleo MPLS | Tráfico de abonados, video, ataques |

El canal OpenFlow va **fuera de banda**: ningún ataque ni congestión del plano de datos puede
cortar la comunicación entre ONOS y los switches.

### 3.2 Núcleo MPLS (anillo de la Tarea 04 con roles nuevos)

IOS `c7200-adventerprisek9-mz.124-24.T5` (soporta MPLS-TE y RSVP), NPE-400, 256 MB.
Se agrega un **PA-GE en el slot 3** para la gestión.

| Router | Rol | Loopback0 | Gi1/0 | Gi2/0 | Gi0/0 (borde) | Gi3/0 (gestión) |
|---|---|---|---|---|---|---|
| R1 | **PE-Norte** | 10.255.255.1 | 10.0.12.1 → P1 | 10.0.14.1 → PE-Sur | 172.20.1.1/24 | 132.1.2.21 |
| R2 | **P1** | 10.255.255.2 | 10.0.12.2 ← PE-Norte | 10.0.23.1 → PE-DC | — | 132.1.2.22 |
| R3 | **PE-DC** | 10.255.255.3 | 10.0.23.2 ← P1 | 10.0.34.1 → PE-Sur | 172.20.100.1/24 | 132.1.2.23 |
| R4 | **PE-Sur** | 10.255.255.4 | 10.0.34.2 ← PE-DC | 10.0.14.2 ← PE-Norte | 172.20.2.1/24 | 132.1.2.24 |

- **OSPF área 0** con loopbacks y enlaces /30. Las LAN de borde son `passive` y la gestión
  (Gi3/0) **no entra a OSPF**.
- **MPLS LDP** en los cuatro enlaces del anillo (`mpls ip`, `mpls ldp router-id Loopback0`).
- **Ingeniería de tráfico.** De PE-Norte a PE-DC hay dos caminos:
  - **vía P1** (R1–R2–R3): reservado para el video;
  - **vía PE-Sur** (R1–R4–R3): el que elige el IGP. Se baja su costo OSPF y el enlace
    **R3–R4 se limita a 2 Mbit/s** (*shaping*) para simular un tramo estrecho.

  Así, el tráfico normal y el ataque van por la ruta del IGP, que se congestiona.
- **Túneles RSVP-TE.** `Tunnel0` PE-Norte → PE-DC y `Tunnel1` de vuelta, con **ruta explícita
  vía P1**, `bandwidth` de 1,5 Mbit/s reservado y `path-option` dinámico de respaldo.
  - El video se dirige al túnel con una ruta estática /32 hacia `srv-video` (y de vuelta hacia
    `vid-N`), **sin `autoroute`**: solo el video usa el túnel.
  - `ip rsvp bandwidth` en las interfaces del anillo.

### 3.3 Dominio SDN (ONOS 2.7.0)

| Switch | Zona | Gestión (eth0) | Conexiones |
|---|---|---|---|
| acc-N | Norte | 132.1.2.11 | usu-N1, usu-N2, vid-N, atk-N · uplink a PE-Norte Gi0/0 |
| dc-1 | DC | 132.1.2.12 | web-1, web-2, NMS (eth1) · uplink a PE-DC Gi0/0 · **2 enlaces** a dc-2 |
| dc-2 | DC | 132.1.2.13 | srv-video · 2 enlaces a dc-1 |

- Open vSwitch en Docker (`gns3/openvswitch`), `protocols=OpenFlow13`,
  `set-controller tcp:132.1.2.1:6653`, `fail-mode secure`.
- **ONOS**: preferido en **Docker** (`onosproject/onos:2.7.0`, 3 GB) en vez del escritorio de la
  tarea. Con el túnel SSH su interfaz web se ve en la PC, arranca en segundos y no hay
  instalación de 40 minutos. **Respaldo:** la VM osboxes con el script de la tarea.
- Apps: `openflow`, `fwd`, `proxyarp`, `acl`, `hostprovider`, `lldpprovider`.
- `fwd` configurado con `matchIpv4Address=true`, `matchTcpUdpPorts=true` y `flowTimeout=60`
  (más que el intervalo de cabeceras de Slowloris). Así hay **un flujo por conexión TCP**.

### 3.4 Zona Sur: L2 legada y auditada

IOSvL2 **sw-Sur** (KVM, 768 MB). Representa la parte del operador que aún no migró a SDN.

| Puerto | Conecta a | VLAN | Endurecimiento |
|---|---|---|---|
| Gi0/0 | PE-Sur Gi0/0 (uplink) | 10 | DAI *trusted*, Root Guard |
| Gi0/1 | usu-S1 (172.20.2.11) | 10 | port-security (máx. 1, sticky), PortFast + **BPDU Guard**, `no lldp transmit/receive`, storm-control |
| Gi0/2 | lento-S (172.20.2.12) | 10 | igual que Gi0/1 |
| Gi0/3 | atk-L2 (172.20.2.66) | 10 | igual que Gi0/1 |
| Gi1/0 | S-MGMT | 99 | SVI de gestión 132.1.2.25, SNMPv3 |

- Además: **DAI** en la VLAN 10 con una ARP ACL estática (no hay DHCP), sw-Sur como **raíz
  de STP** (prioridad 4096) y LLDP solo en el uplink.
- **Auditoría:** el script `auditoria_l2.py` recorre los `show` de cada control y arma la
  tabla *control → evidencia → resultado* que va al informe.

### 3.5 Hosts

Una sola imagen Docker **`capstone-host`** (Ubuntu 20.04, igual que el banco del paper [5]):
Apache 2.4, `slowhttptest`, `curl`, `iperf3`, Python 3 + Scapy, `dsniff`, `iproute2` (`tc netem`)
y `tcpdump`. El rol se elige con la variable `ROL`.

| Host | IP / gw | Zona | `ROL` | Comportamiento |
|---|---|---|---|---|
| usu-N1, usu-N2 | 172.20.1.11 / .12 → .1 | Norte | `usuario` | Navegan contra web-1 y web-2 con pausas aleatorias y registran el tiempo de respuesta |
| vid-N | 172.20.1.30 → .1 | Norte | `video-cli` | `iperf3` hacia srv-video a 1 Mbit/s constante (streaming) |
| **atk-N** | 172.20.1.66 → .1 | Norte | `atacante` | `slowhttptest -H` (Slowloris) contra web-1 |
| usu-S1 | 172.20.2.11 → .1 | Sur | `usuario` | Igual que usu-N |
| **lento-S** | 172.20.2.12 → .1 | Sur | `lento` | Usuario legítimo con `tc netem` (300 ms, 256 kbit/s). El detector **no** debe bloquearlo |
| **atk-L2** | 172.20.2.66 → .1 | Sur | `atacante-l2` | ARP spoofing, BPDU falsos, inyección LLDP y *MAC flooding*, todo con Scapy |
| web-1, web-2 | 172.20.100.10 / .11 → .1 | DC | `web` | Apache 2.4, `MaxRequestWorkers` 150, `mod_status`; `mod_reqtimeout` apagado en el caso base |
| srv-video | 172.20.100.20 → .1 | DC | `video-srv` | Servidor `iperf3` |
| NMS (eth1) | 172.20.100.5 | DC | — | Sondas de servicio desde dentro del DC |

### 3.6 NMS (VM Ubuntu Server 22.04 + Docker compose, 2 GB)

- `eth0` = 132.1.2.5 (gestión, salida a Internet por br-mgmt) · `eth1` = 172.20.100.5
  (ruta a 172.20.0.0/16 vía 172.20.100.1).
- Prometheus · Grafana · `snmp_exporter` (SNMPv3) · `apache_exporter` (×2) ·
  `blackbox_exporter` · `snmptrapd` · **`detector.py`**.
- Dashboards:
  - **Servicio**: workers de Apache y tiempo de respuesta por usuario.
  - **SDN**: flujos por IP de origen y bloqueos.
  - **Núcleo**: tráfico por enlace, estado de interfaces y del túnel TE.

### 3.7 Lógica del detector (`detector.py`)

1. Cada `T` segundos (5 s por defecto; se varía en E5): `GET /onos/v1/flows`.
2. Agrupa por IP de origen los flujos hacia TCP/80 y calcula: conexiones simultáneas, duración
   media y bytes/s por flujo.
3. Firma *low-and-slow*: **más de N conexiones** (por defecto 40), **con menos de R bytes/s**
   cada una, **durante más de D segundos**. Los umbrales se calibran con E1 y E5.
4. Bloquea con `POST /onos/v1/acl/rules {"srcIp": "<ip>/32", "action": "DENY"}`. ONOS instala
   la regla de descarte en el switch donde está el atacante (acc-N).
5. Expone métricas a Prometheus (`detector_flows_por_origen`, `detector_bloqueos_total`) y deja
   un registro JSON de cada decisión. Desbloqueo manual con `DELETE`.

## 4. Construcción por capas

Cada capa termina **funcionando y verificada**, con un snapshot de la VM (`qm snapshot <vmid> capaN`).
Si el tiempo se acaba, lo construido hasta la última capa ya es presentable.

| Capa | Contenido | Prioridad | Fechas tentativas |
|---|---|---|---|
| **0** | Base: br-mgmt, Cloud, imágenes y plantillas | Imprescindible | sáb 28-nov |
| **1** | Núcleo IP + SDN + **DoS** (E1–E5) | **Máxima, es el proyecto** | 29-nov → 1-dic |
| **2** | **MPLS/RSVP-TE** + **SNMP** (T1, T2, S1) | Alta, la exige el sílabo | 2 → 3-dic |
| **3** | **Zona Sur L2 auditada** (A0–A4) ✅ | Alta, la exige el sílabo | hecha el 2-dic |
| **4** | Extras: Suricata, ataque distribuido, corte durante el ataque | Opcional | 6-dic |
| **5** | Informe final, deck, guion, ensayo y video | Imprescindible | 7 → 9-dic |

### Capa 0 — Base ✅ (2026-11-30)

- [x] VM arrancada; la VPN WireGuard levanta sola.
- [x] `br-mgmt` (132.1.2.254/24) en `/etc/netplan/95_capstone_br_mgmt.yaml` + NAT con `capstone-nat.service` (MASQUERADE + `ACCEPT` de br-mgmt en `DOCKER-USER`).
- [x] Imágenes `c7200-adventerprisek9-mz.124-24.T5.image` e `vios_l2-adventerprisek9-m.03.2017.qcow2` subidas desde la PC por `scp` (MD5 verificado).
- [x] Plantillas por API con `gns3/crear_plantillas.py` (idempotente): `C7200-PE` (slot0 **C7200-IO-GE-E**), `IOSvL2`, `OpenvSwitch-Mgmt` (10 if.), `ONOS-2.7.0` (Docker, `ONOS_APPS` **con `gui`**), `capstone-host` (`gns3/capstone-host/`), `NMS-Ubuntu-22.04` (cloud image 12 GiB + `seed-nms.iso` de `gns3/nms-seed/`, llaves de la VM y de la PC).
- [x] **Verificado** con `gns3/prueba_capa0.py` (proyecto `Capa0-Prueba`): ping a los 6 nodos, router/host/NMS con Internet, ONOS READY en < 1 min, GUI por túnel SSH, OVS ↔ ONOS OF1.3 fuera de banda.
- Lecciones: plantillas QEMU por API necesitan `platform: x86_64`; crear proyectos con `auto_close: false`; la imagen Docker de ONOS solo activa lo que está en `ONOS_APPS` (la GUI incluida); el NMS queda listo solo en 73 s (cloud-init).
- Documentación paso a paso: `informe_instalacion/` (capturas + `Guia_Laboratorio_Capstone.docx`, 18 págs.).

### Capa 1 — Núcleo IP + SDN + defensa contra DoS ✅ (2026-11-30)

- [x] `gns3/build_project.py crear|arrancar|sdn|estado` → proyecto **`Capstone-Hibrida`** (`03719018-4f40-4e10-8275-0fbaacdae755`): 22 nodos, 31 enlaces (por nombre de puerto), 5 zonas dibujadas.
- [x] Routers con OSPF (startup-config por REST); borde pasivo; Gi3/0 fuera de OSPF + ACL `PROTEGE-GESTION` en los bordes.
- [x] 3 OVS → ONOS (OF1.3, `fail-mode secure`, DPID `…0a01/…0dc1/…0dc2`); `fwd` por conexión (`matchIpv4Address`, `matchTcpUdpPorts`, `flowTimeout 60`).
- [x] Hosts con `ROL` (`capstone-host:1.1`): usuario (métricas :9200), lento (netem 300 ms/256 kbit + descargas), video-cli, web (Timeout configurable), atacante (`ataque`).
- [x] NMS (`nms/`, `bash nms/desplegar.sh`): Prometheus + Grafana + blackbox (compose) y, por systemd, `apache_status.py` (la imagen apache_exporter ya no existe) y **`detector.py`** (graba flujos en `/var/log/detector/flujos.jsonl`).
- [x] Experimentos con `nms/experimentos/correr.sh` + `experimento.py`; E5 por `replay.py`. Resultados en `resultados/` y en los capítulos V–VI de la guía.
- **Resultados:** E2 tumba web-1 con 33 kbit/s (timeouts de 10 s en todos los abonados); detección a los 30 s; bloqueo a los 29,5 s sin falsos positivos; recuperación ≈ ⌈conexiones/150⌉ × `Timeout` (E4 60 s → ~200 s; E4b 20 s → ~92 s, mediana durante el ataque 0,11 s). Punto de operación **N = 80, D = 20, T = 5** (máx. legítimo 34; lento-S ≤ 7).
- **Estado al cerrar la sesión:** detector `MODO=bloquear N=80`; web-1 con `Timeout 20` en caliente, web-2 con 60 (la imagen trae 60 por defecto).
- **GUI en la VPN** (2026-11-30): Grafana `http://<IP-VPN>:3000` (admin/capstone) y ONOS `http://<IP-VPN>:8181/onos/ui` (onos/rocks), por `socat` (`capstone-gui@{grafana,onos}`, solo en la IP de la VPN). Unidades en `gns3/vm/`.
- Captura 40 (topología GNS3) tomada por Gerson el 2026-11-30.

### Capa 2 — MPLS/RSVP-TE + SNMP ✅ (2026-11-30)

- [x] `build_project.py capa2` aplica en caliente por consola y reescribe el startup-config (con `CAPA = 2`, `crear` ya genera los routers con todo). Datos en tablas: `COSTOS`, `ESTRECHO`, `TUNELES`, `ENGINE`.
- [x] LDP en los 4 enlaces del anillo (`mpls ldp router-id Loopback0 force`); traceroute con etiquetas.
- [x] Costos OSPF: vía PE-Sur 5+5, vía P1 10+10 → el IGP prefiere PE-Sur; tramo PE-Sur ↔ PE-DC con `shape average 2000000` (política `ESTRECHO-2M`) en ambos sentidos → 1,96 Mbit/s medidos.
- [x] `Tunnel0`/`Tunnel1` con ruta explícita `VIA-P1`, 1,5 Mbit/s RSVP, `path-option 2 dynamic`, /32 del video sin autoroute. `ip rsvp bandwidth` 100 Mbit/s (Gi) y 2 Mbit/s (tramo estrecho).
- [x] SNMPv3 authPriv (SHA + AES-128, usuario `nms`, ACL 99 = NMS, engineID fijo `…010N`) en los 4 routers; `snmp_exporter` (módulo if_mib + `nms/snmp/auth.yml`) → 4 targets `up`; fila «Núcleo» en Grafana.
- [x] Traps v3 `linkDown`/`linkUp` (authPriv) recibidos y descifrados por `snmptrapd` en `/var/log/snmptraps.log`. **Trampa:** la unidad de Ubuntu corre como `Debian-snmp` con activación por socket; con un `ExecStart` propio el proceso no recibía nada → se desactiva `snmptrapd.socket` y el override da `CAP_NET_BIND_SERVICE` + log propiedad de `Debian-snmp` (`nms/snmp/snmptrapd-override.conf`).
- **Experimentos** (`nms/experimentos/te.sh`, `s1.sh`):

| Exp. | Resultado |
|---|---|
| T0 | Video 1 Mbit/s por el túnel, sin carga: 0 % de pérdida |
| T1 | Sin TE (video por el tramo estrecho + 3 Mbit/s de carga): **48,1 % de pérdida** (50,1 / 49,0 / 45,3) |
| T2 | Con TE (video por P1): **0 % en las 3 corridas**, jitter 2,4–4,0 ms; además la carga sube de ~1,5 a ~1,9 Mbit/s |
| S1 | Shutdown de PE-Norte Gi1/0: Tunnel0 pasa a la opción dinámica (por PE-Sur) en ~8,5 s; ver la guía §7.6 |

### Capa 3 — Zona Sur L2 auditada ✅ (2026-12-02)

- [x] `build_project.py capa3`: sw-Sur con la tabla 3.4 en caliente por consola + `write memory` (IOSvL2 es QEMU: la NVRAM vive en el disco del proyecto). Datos en `SUR_GW`, `SUR_ACCESO`, `SUR_MGMT`; las MAC de la ACL ARP salen de `mac_address` de cada nodo Docker (fija) y la del gateway se lee en vivo de PE-Sur.
- [x] VLAN 10 (datos) / 99 (gestión, SVI 132.1.2.25) / 999 (sin uso, apagados); DAI con ACL estática `ARP-SUR`; rapid-PVST con raíz 4096; PortFast + BPDU Guard y Root Guard en el uplink; port-security 1 MAC sticky en *restrict*; LLDP solo en el uplink; errdisable recovery 30 s; SNMPv3 (engineID `…0105`) + traps.
- [x] Hosts usu-S1, lento-S (netem) y atk-L2 ya existían desde la Capa 1. Nuevo `ataque-l2` (Scapy) en `capstone-host:1.1` (imagen reconstruida en la VM).
- [x] `auditoria_l2.py base|endurecido` → `resultados/auditoria_l2_{base,endurecido}.{md,json,log}`.
- [x] NMS: usuario v3 del sw-Sur en `snmptrapd.conf` y target en `prometheus.yml` (5 equipos SNMP `up`).
- **✅ Verificación:** usu-S1 → web-1 HTTP 200 cruzando el núcleo; con la línea base los 5 ataques tienen efecto y con el switch endurecido los 5 quedan frenados. Repetido tras reiniciar el sw-Sur (persistencia OK).
- **Hallazgo (A0):** de fábrica todos los puertos estaban en la VLAN 1, **Gi1/0 (S-MGMT) incluido** → la LAN del Sur y la gestión eran un solo dominio de difusión: atk-L2 con una IP 132.1.2.x llegaba a la API de ONOS (HTTP 200) saltándose la ACL `PROTEGE-GESTION`.
- **Limitaciones de IOSvL2:** sin `storm-control` ni traps `port-security`/`errdisable` → los eventos van al NMS como traps de syslog (`snmp-server enable traps syslog`, nivel warnings). Cuidado: `snmp-server enable traps` sin argumentos activa todos.

| Ataque | Herramienta | Control | Línea base | Endurecido |
|---|---|---|---|---|
| A0 Salto a gestión | `ip addr` + curl | VLAN 10 ≠ 99 | API de ONOS HTTP 200 | HTTP 000 |
| A1 ARP spoofing | `ataque-l2 arp` | DAI + ACL estática | víctima y GW envenenados | 20/20 respuestas descartadas |
| A2 BPDU prioridad 0 | `ataque-l2 bpdu` (Tarea 03) | BPDU Guard / Root Guard | atacante = raíz | Gi0/3 err-disabled, trap BLOCK_BPDUGUARD, vuelve a los 30 s |
| A3 Inyección LLDP | `ataque-l2 lldp` (PC01) | LLDP solo en el uplink | aparece «CORE-FALSO» | sin vecino |
| A4 MAC flooding | `ataque-l2 macflood` | port-security restrict | tabla 14 → 3014 | tabla igual, 3000 violaciones |

### Capa 4 — Extras (solo si sobra tiempo)

- [ ] Suricata en un contenedor con espejo OVS de dc-1 (IDS clásico al lado del detector por flujos).
- [ ] E6: ataque distribuido desde atk-N y un segundo atacante.
- [ ] Demo combinada: corte de un enlace del núcleo **durante** el ataque; la defensa sigue funcionando.

### Capa 5 — Entregables

- [ ] Avance 2 / informe de instalación (con capturas de cada capa, tomadas al ejecutar).
- [ ] Informe final en Word (mismo pipeline que `avance_01/`).
- [ ] Deck HTML + `resumen.md` + `guion.md`.
- [ ] Ensayo cronometrado **desde la red de la universidad**.
- [ ] Video de respaldo de la demo completa.

## 5. Recursos (18 GB)

| Pieza | RAM |
|---|---|
| ONOS (Docker) | 3 GB |
| NMS (VM) | 2 GB |
| 4× C7200 (Dynamips, 256 MB + sobrecarga) | ~1,5 GB |
| sw-Sur IOSvL2 | 0,8 GB |
| 3 OVS + 10 hosts Docker | ~1,2 GB |
| Sistema de la GNS3 VM | ~1 GB |
| **Total** | **~9,5 GB**, con ~8 GB de margen para Suricata, Kali o la VM ONOS de respaldo |

## 6. Riesgos

| Riesgo | Mitigación |
|---|---|
| Afectar otros servicios del servidor | RAM fija, CPU con baja prioridad, VM apagada fuera de las sesiones |
| Dynamips consume CPU por la virtualización anidada | *idle-pc* en la plantilla; vigilar la carga del host |
| No están las imágenes C7200 / IOSvL2 | Están en la GNS3 VM local (las usaron las Tareas 03 y 04); se suben por la VPN |
| ONOS en Docker se comporta distinto que la VM | La VM osboxes queda como respaldo; los dos son 2.7.0 |
| El aula bloquea el UDP de WireGuard | Probar antes desde la universidad; video de respaldo; túnel SSH como alternativa |
| Falta de tiempo | Capas por prioridad: la Capa 1 sola ya es un proyecto completo |

## 7. Reversión

```
qm stop <vmid> && qm destroy <vmid> --purge   # borra la VM y sus discos
# + quitar el peer de WireGuard de la VM
```
