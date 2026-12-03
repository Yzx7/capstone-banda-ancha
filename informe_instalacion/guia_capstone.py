#!/usr/bin/env python3
"""Guía de laboratorio (Word) del Capstone: instalación paso a paso, capa por capa.

    python anotar_capturas.py     # capturas_raw/ -> capturas_doc/ (recuadros rojos)
    python guia_capstone.py       # escribe privado/entregables/Guia_Laboratorio_Capstone.docx

Estilo: guia_estilo.py (el mismo de la Tarea 04 y de la guía de ONOS).
Las capturas de consola son la salida REAL de cada comando, dibujada por
tools/term.py; el texto crudo está junto a cada PNG en capturas_raw/.
Cada capa nueva se agrega como un capítulo más.
"""
import os
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Cm, Pt

import guia_estilo as E

AQUI = os.path.dirname(os.path.abspath(__file__))
CAPT = os.path.join(AQUI, "capturas_doc")
FIGS = os.path.join(AQUI, "..", "figuras")
sys.path.insert(0, os.path.join(AQUI, "..", "tools"))
import integrantes  # noqa: E402  (datos personales en privado/, fuera del repo)

SALIDA = os.environ.get("SALIDA_DOCX", integrantes.salida("Guia_Laboratorio_Capstone.docx"))

CURSO = "Redes de Banda Ancha"
DOCENTE = "Daniel Díaz Ataucuri"
LEMA = "Año de la Esperanza y el Fortalecimiento de la Democracia"
INTEGRANTES = integrantes.cargar(", ")


class Figuras:
    """Numera las figuras por capítulo: 3.1, 3.2... Si una captura aún no existe
    (p. ej. las de la GUI de GNS3) deja un aviso en vez de fallar."""

    def __init__(self):
        self.cap = 0
        self.n = 0

    def capitulo(self, numero):
        self.cap, self.n = numero, 0

    def __call__(self, doc, archivo, pie, ancho_cm=15.5, carpeta=CAPT):
        self.n += 1
        ruta = os.path.join(carpeta, archivo)
        if not os.path.exists(ruta):
            E.recuadro(doc, f"Figura {self.cap}.{self.n} pendiente:", f"`{archivo}` — {pie}")
            return None
        return E.figura(doc, ruta, f"{self.cap}.{self.n}", pie, ancho_cm)


FIG = Figuras()


def cap(doc, numero, romano, titulo, salto=True):
    FIG.capitulo(numero)
    E.capitulo(doc, romano, titulo, salto=salto)


# ---------------------------------------------------------------- portada

def portada(doc):
    SERIF = "Times New Roman"

    def centrado(texto, negrita=False, despues=0, mayusculas=False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(despues)
        p.paragraph_format.line_spacing = 1.6
        if texto:
            E._fuente(p.add_run(texto.upper() if mayusculas else texto),
                      nombre=SERIF, tam=12, negrita=negrita)
        return p

    centrado(f"“{LEMA}”", despues=28)
    centrado("Universidad Nacional Mayor de San Marcos", negrita=True, mayusculas=True)
    centrado("(Universidad del Perú, Decana de América)", despues=17)
    centrado("Facultad de Ingeniería Electrónica y Eléctrica", negrita=True, mayusculas=True)
    centrado("Escuela Académico Profesional de Ingeniería de Telecomunicaciones", despues=17)
    escudo = doc.add_paragraph()
    escudo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    escudo.paragraph_format.space_after = Pt(17)
    escudo.add_run().add_picture(os.path.join(AQUI, "recursos", "escudo_unmsm.png"),
                                 width=Cm(4.0), height=Cm(4.55))
    centrado("ASIGNATURA:", negrita=True)
    centrado(CURSO, despues=10)
    centrado("ACTIVIDAD:", negrita=True)
    centrado("Proyecto Capstone — Guía de instalación: red de banda ancha híbrida "
             "MPLS + SDN con defensa automática ante DoS lentos", despues=10)
    centrado("DOCENTE:", negrita=True)
    centrado(DOCENTE, despues=10)
    centrado("INTEGRANTES:", negrita=True, despues=4)
    for nombre, codigo in INTEGRANTES:
        centrado(f"{nombre}{'  ·  ' + codigo if codigo else ''}")
    centrado("", despues=10)
    centrado("Perú - Lima", negrita=True)
    centrado("2026", negrita=True)
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ------------------------------------------------------------- capítulo 1

def cap1(doc):
    cap(doc, 1, "I", "Introducción", salto=False)
    E.parrafo(doc,
        "Esta guía documenta, paso a paso y con la salida real de cada comando, la "
        "construcción del laboratorio del Proyecto Capstone del curso. El escenario es una "
        "**red de banda ancha híbrida**: un núcleo **MPLS/RSVP-TE** de operador, dominios "
        "de acceso y de centro de datos gestionados por un controlador **SDN (ONOS 2.7.0)**, "
        "una zona **L2 legada auditada** y un plano de **gestión fuera de banda** con SNMPv3. "
        "Sobre esa red, el aporte del grupo es la **detección y mitigación automática de "
        "ataques DoS lentos** (*low-and-slow*, tipo Slowloris) desde el controlador.")
    FIG(doc, "topologia_final.png",
        "Topología final del Capstone: núcleo MPLS (PE-Norte, P1, PE-DC, PE-Sur), dominios "
        "SDN Norte y DC, zona Sur L2 y red de gestión 132.1.2.0/24.", carpeta=FIGS)

    E.seccion(doc, "1.1", "Construcción por capas")
    E.parrafo(doc,
        "En vez de cuatro maquetas sueltas se construye **una sola topología** que crece por "
        "capas. Cada capa termina funcionando y verificada antes de pasar a la siguiente, "
        "así lo construido hasta la última capa ya es presentable.")
    E.tabla(doc, ["Capa", "Contenido", "Capítulo"], [
        ["0", "Base: VM de GNS3, red de gestión, imágenes y plantillas", "II y III"],
        ["1", "Núcleo IP + dominio SDN + defensa contra DoS lento (E1–E5)", "V y VI"],
        ["2", "MPLS LDP, túneles RSVP-TE con reserva de ancho de banda y SNMPv3", "VII"],
        ["3", "Zona Sur L2 endurecida y auditada (ARP, STP, LLDP, MAC flooding)", "VIII"],
    ], anchos=[1.5, 11, 3])

    E.seccion(doc, "1.2", "Planos de la red")
    E.tabla(doc, ["Plano", "Red", "Qué viaja"], [
        ["Gestión y control (fuera de banda)", "132.1.2.0/24 (switch S-MGMT)",
         "OpenFlow ONOS ↔ OVS, SNMPv3, SSH y acceso a las interfaces web"],
        ["Datos", "172.20.0.0/16 por zonas",
         "Tráfico de abonados, video y ataques, enrutado por el núcleo MPLS"],
    ], anchos=[4.5, 4.5, 7])
    E.parrafo(doc,
        "El canal OpenFlow va **fuera de banda**: ni un ataque ni la congestión del plano de "
        "datos pueden cortar la comunicación entre ONOS y los switches.")


# ------------------------------------------------------------- capítulo 2

def cap2(doc):
    cap(doc, 2, "II", "Infraestructura del laboratorio")
    E.parrafo(doc,
        "Una PC de 16 GB no alcanza para la topología completa (ONOS solo pide 3 GB). Por eso "
        "el servidor de GNS3 corre en una máquina virtual dedicada, **`gns3-capstone`**, "
        "dentro de un servidor Proxmox VE con virtualización anidada. La GUI de GNS3 de la "
        "PC se conecta a ella como **servidor remoto** a través de una VPN WireGuard.")
    E.tabla(doc, ["Parámetro", "Valor"], [
        ["Hipervisor", "Proxmox VE 9 (KVM anidado)"],
        ["VM", "`gns3-capstone`: GNS3 VM oficial KVM **2.2.58.1**"],
        ["CPU / RAM", "8 vCPU · **18 GB fijos** (sin *ballooning*)"],
        ["Discos", "20 GB sistema + 488 GB para `/opt` (imágenes y proyectos)"],
        ["Red", "`eth0` (salida a Internet por NAT) · `wg0` 10.99.0.8 (VPN)"],
        ["Servidor GNS3", "`http://10.99.0.8:80` (GUI → *Remote server*)"],
    ], anchos=[3.5, 12.5])

    E.seccion(doc, "2.1", "Encendido de la VM")
    E.parrafo(doc,
        "La VM comparte el servidor con otros servicios, así que se mantiene **apagada fuera "
        "de las sesiones de trabajo** (`onboot 0`) y con prioridad de CPU baja "
        "(`cpuunits 50`). Se enciende desde el Proxmox:")
    E.codigo(doc, ["qm status 110", "qm start 110"])
    FIG(doc, "01_proxmox_qm_start_110.png",
        "Encendido de la VM: 18 GB fijos, `balloon 0`, `cpuunits 50`; pasa de "
        "*stopped* a *running*.")
    E.recuadro(doc, "Importante:",
        "Antes de apagar la VM (`qm shutdown 110`) hay que detener ONOS con "
        "`onos-service stop` o apagar sus nodos desde GNS3. Si se corta con ONOS "
        "corriendo, su almacenamiento Atomix queda bloqueado y la GUI se queda en "
        "*«not ready»* para siempre.")


# ------------------------------------------------------------- capítulo 3

def cap3(doc):
    cap(doc, 3, "III", "Capa 0: preparación de la GNS3 VM")
    E.parrafo(doc,
        "La VM recién importada no tiene imágenes ni plantillas. En esta capa se deja lista "
        "la base que usarán todas las demás: las imágenes de los equipos, la red de gestión "
        "con salida a Internet y una plantilla de GNS3 por cada tipo de nodo.")

    E.seccion(doc, "3.1", "Imágenes de Cisco: C7200 e IOSvL2")
    E.parrafo(doc,
        "Son las mismas imágenes que usaron las tareas de STP y de NMS. Se copian desde la PC "
        "con `scp` y se **comprueba el MD5** en ambos lados: GNS3 identifica las imágenes "
        "por su hash y una copia corrupta da fallos difíciles de diagnosticar.")
    E.codigo(doc, [
        "# en la PC (Git Bash)",
        "scp c7200-adventerprisek9-mz.124-24.T5.image vios_l2-adventerprisek9-m.03.2017.qcow2 \\",
        "    gns3-capstone:/tmp/",
        "md5sum c7200-*.image vios_l2-*.qcow2   # 6b89d0d8...  y  8f14b500...",
    ])
    FIG(doc, "02_imagenes_c7200_iosvl2_md5.png",
        "Imágenes en `/opt/gns3/images/IOS` y `/QEMU`; el MD5 coincide con el de la PC.")

    E.seccion(doc, "3.2", "Red de gestión: puente br-mgmt con NAT")
    E.parrafo(doc,
        "La red de gestión 132.1.2.0/24 necesita dos cosas: salida a Internet (para instalar "
        "paquetes en los nodos) y ser alcanzable desde la PC (para ver las GUI de ONOS y "
        "Grafana). Ambas se resuelven con un **puente Linux dentro de la GNS3 VM**, "
        "`br-mgmt` = 132.1.2.254/24, que hace de *gateway*. En GNS3 un nodo **Cloud** "
        "conecta ese puente al switch de gestión.")
    E.subseccion(doc, "3.2.1", "Puente con netplan")
    E.parrafo(doc,
        "Se declara en un archivo propio de netplan, para no tocar los que trae la GNS3 VM. "
        "El puente no tiene interfaces físicas: GNS3 le irá agregando una interfaz *tap* por "
        "cada nodo Cloud.")
    FIG(doc, "03_netplan_br_mgmt.png",
        "`/etc/netplan/95_capstone_br_mgmt.yaml` y `netplan apply`: `br-mgmt` queda con "
        "132.1.2.254/24.")
    E.subseccion(doc, "3.2.2", "NAT persistente")
    E.parrafo(doc,
        "El NAT hacia `eth0` se aplica con un *script* y un servicio de **systemd** que corre "
        "después de Docker. Docker reescribe `iptables` al arrancar, por eso además se "
        "aceptan explícitamente los paquetes de `br-mgmt` en la cadena `DOCKER-USER`.")
    FIG(doc, "04_nat_br_mgmt_systemd.png",
        "`capstone-nat.sh` + `capstone-nat.service`: regla `MASQUERADE` para 132.1.2.0/24 y "
        "`ACCEPT` de `br-mgmt` en `DOCKER-USER`.")

    E.seccion(doc, "3.3", "Imágenes Docker")
    E.parrafo(doc,
        "Los switches SDN, el controlador y los hosts son contenedores Docker: arrancan en "
        "segundos y consumen muy poca memoria comparados con una VM.")
    E.tabla(doc, ["Imagen", "Uso"], [
        ["`gns3/openvswitch:latest`", "Switches SDN acc-N, dc-1 y dc-2 (Open vSwitch 2.17)"],
        ["`onosproject/onos:2.7.0`", "Controlador SDN, la misma versión que la tarea de ONOS"],
        ["`ubuntu:20.04`", "Base de la imagen propia de los hosts"],
    ], anchos=[5.5, 10.5])
    FIG(doc, "05_docker_pull_ovs_onos_ubuntu.png", "Descarga de las tres imágenes base.")
    E.subseccion(doc, "3.3.1", "Imagen propia capstone-host")
    E.parrafo(doc,
        "Todos los hosts (usuarios, atacantes, servidores web y de video) salen de **una sola "
        "imagen**. Es Ubuntu 20.04 con **Apache 2.4.41**, la misma versión del banco de "
        "pruebas del artículo de referencia, más las herramientas de ataque y medición. "
        "El papel de cada nodo se elige con la variable de entorno `ROL`.")
    E.codigo(doc, [
        "FROM ubuntu:20.04",
        "RUN apt-get install -y apache2 slowhttptest curl iperf3 python3-scapy \\",
        "        python3-requests dsniff iproute2 iputils-ping tcpdump ... \\",
        "    && a2enmod status",
        "COPY entrypoint.sh /usr/local/bin/      # lanza /opt/capstone/roles/$ROL.sh",
        "COPY roles/ /opt/capstone/roles/        # web.sh, video-srv.sh, ...",
    ])
    E.parrafo(doc,
        "El rol `web` apaga `mod_reqtimeout`, que Ubuntu trae activo y que atenúa Slowloris. "
        "Así el caso base no tiene defensa en el servidor, y luego se compara con "
        "`REQTIMEOUT=on`.")
    FIG(doc, "06_docker_build_capstone_host.png",
        "`docker build` de `capstone-host:1.0` y comprobación de Apache 2.4.41, slowhttptest, "
        "iperf3, Scapy y dsniff dentro de la imagen.")

    E.seccion(doc, "3.4", "Imagen del NMS: Ubuntu 22.04 con cloud-init")
    E.parrafo(doc,
        "El NMS (Prometheus, Grafana, exportadores SNMP y el detector) es una VM QEMU hecha "
        "con la **imagen cloud oficial de Ubuntu 22.04**, ampliada a 12 GB. Su configuración "
        "inicial va en un ISO `cidata` que **cloud-init** lee en el primer arranque: usuario, "
        "llaves SSH, direcciones IP y paquetes (Docker y compose). Como el NMS sale a "
        "Internet por `br-mgmt`, queda instalado solo, sin tocar su consola.")
    E.codigo(doc, [
        "#cloud-config                         # user-data (extracto)",
        "hostname: nms",
        "packages: [docker.io, docker-compose-v2, snmp, snmptrapd,",
        "           python3-requests, python3-prometheus-client, ...]",
        "",
        "# network-config: ens3 = 132.1.2.5/24 (gw .254) · ens4 = 172.20.100.5/24",
    ])
    FIG(doc, "07_nms_imagen_jammy_y_seed.png",
        "Descarga de la imagen cloud, ampliación a 12 GiB y armado de `seed-nms.iso` con "
        "`xorriso` (en un contenedor Alpine, porque la GNS3 VM no trae `cloud-localds`).")

    E.seccion(doc, "3.5", "Plantillas de GNS3 por la API REST")
    E.parrafo(doc,
        "Las plantillas se crean con `crear_plantillas.py`, que llama a la API REST del "
        "servidor GNS3 (`POST /v2/templates`). Es lo mismo que el asistente *New template* "
        "de la GUI, pero queda escrito y se puede rehacer idéntico en un minuto.")
    E.tabla(doc, ["Plantilla", "Tipo", "Configuración clave"], [
        ["C7200-PE", "Dynamips", "NPE-400, 256 MB; slot 0 `C7200-IO-GE-E` (Gi0/0 = borde), "
                                 "PA-GE en slots 1–3 (anillo y gestión); *idle-pc* 0x60210c60"],
        ["IOSvL2", "QEMU", "768 MB, 8 puertos e1000 con nombres `Gi{1}/{0}`"],
        ["OpenvSwitch-Mgmt", "Docker", "10 interfaces; `MANAGEMENT_INTERFACE=1` saca `eth0` "
                                       "del puente OVS para usarla como gestión"],
        ["ONOS-2.7.0", "Docker", "`ONOS_APPS=gui,drivers,openflow,fwd,proxyarp,acl,…`"],
        ["capstone-host", "Docker", "Imagen propia; `ROL=usuario` por defecto"],
        ["NMS-Ubuntu-22.04", "QEMU", "2 GB, 2 vCPU, 2 NIC `virtio-net-pci`, CD `seed-nms.iso`"],
    ], anchos=[3.5, 2.2, 10.3])
    FIG(doc, "08_plantillas_api_rest.png",
        "`python3 crear_plantillas.py`: las seis plantillas del Capstone junto a las "
        "integradas de GNS3.")
    E.recuadro(doc, "Incidencia:",
        "La primera versión de las plantillas QEMU no tenía `platform: x86_64`. GNS3 las "
        "aceptó, pero al crear un nodo respondió *«QEMU binary path qemu-system-None is not "
        "found»*. Por la API hay que indicar la plataforma (o `qemu_path`); el asistente de "
        "la GUI la completa solo.")


# ------------------------------------------------------------- capítulo 4

def cap4(doc):
    cap(doc, 4, "IV", "Capa 0: verificación")
    E.parrafo(doc,
        "Para dar por cerrada la capa se arma un proyecto de prueba, `Capa0-Prueba` "
        "(`prueba_capa0.py`), con **un nodo de cada plantilla** colgado del switch de gestión "
        "S-MGMT y de la nube `br-mgmt`. Las direcciones se fijan antes del arranque por la "
        "API: en los contenedores se escribe su `/etc/network/interfaces` y en el router su "
        "*startup-config*.")
    E.tabla(doc, ["Nodo", "Plantilla", "Gestión"], [
        ["Cloud-MGMT", "Cloud → `br-mgmt`", "132.1.2.254 (gateway)"],
        ["R-prueba", "C7200-PE", "Gi3/0 132.1.2.21"],
        ["sw-prueba", "IOSvL2", "Vlan1 132.1.2.25"],
        ["ovs-prueba", "OpenvSwitch-Mgmt", "eth0 132.1.2.11"],
        ["ONOS-1", "ONOS-2.7.0", "eth0 132.1.2.1"],
        ["host-prueba", "capstone-host", "eth0 132.1.2.50"],
        ["NMS", "NMS-Ubuntu-22.04", "ens3 132.1.2.5"],
    ], anchos=[3.5, 5.5, 7])
    FIG(doc, "20_gns3_topologia_capa0_prueba.png",
        "Proyecto `Capa0-Prueba` en la GUI de GNS3, todos los nodos encendidos (captura de "
        "la GUI de escritorio).")
    E.recuadro(doc, "Incidencia:",
        "Por defecto GNS3 **cierra un proyecto —y apaga sus nodos— cuando se desconecta su "
        "último cliente** (`auto_close`). Al cerrar la pestaña de la web-ui el proyecto se "
        "cerró y ONOS se detuvo. Con un servidor remoto al que se entra y sale varias veces "
        "conviene crear los proyectos con `\"auto_close\": false`.")

    E.seccion(doc, "4.1", "Alcance en la red de gestión")
    E.parrafo(doc,
        "Desde la GNS3 VM se ve la interfaz *tap* que GNS3 agregó al puente para la nube, y "
        "los seis equipos responden al ping:")
    FIG(doc, "09_red_gestion_tap_y_pings.png",
        "`gns3tap0-0` es miembro de `br-mgmt`; los seis nodos con IP responden sin pérdidas.")

    E.seccion(doc, "4.2", "Router C7200 y switch IOSvL2")
    E.parrafo(doc,
        "Las consolas de los equipos Cisco se leen con `consola.py`, un cliente telnet mínimo "
        "que envía los comandos a la consola de GNS3 y devuelve la transcripción. El router "
        "sale a Internet por el NAT de `br-mgmt`:")
    FIG(doc, "10_r_prueba_c7200_internet.png",
        "C7200 con IOS 12.4(24)T5: Gi3/0 *up/up* con la IP escrita por la API (*NVRAM*) y "
        "ping a 1.1.1.1 al 100 %.")
    FIG(doc, "11_sw_prueba_iosvl2_svi.png",
        "IOSvL2 15.2: SVI de gestión en la Vlan1 y ping al gateway `br-mgmt`.")

    E.seccion(doc, "4.3", "Open vSwitch y host")
    FIG(doc, "12_ovs_y_host_docker.png",
        "OVS 2.17.12: `eth0` tiene la IP de gestión y **no** está en `br0` (sus puertos son "
        "eth1–eth9). El host sale a Internet (ping y HTTPS a google.com).")

    E.seccion(doc, "4.4", "Controlador ONOS")
    E.parrafo(doc,
        "ONOS en Docker queda **READY en menos de un minuto**, frente a los ~40 minutos de "
        "instalar la VM con el *script* del libro, y activa solas las aplicaciones de "
        "`ONOS_APPS`:")
    FIG(doc, "13_onos_docker_ready_apps.png",
        "API REST de ONOS: el nodo 132.1.2.1 en estado READY y las aplicaciones activas.")
    E.recuadro(doc, "Incidencia:",
        "La GUI respondía **404**. A diferencia de la instalación del libro, la imagen Docker "
        "solo activa las apps que se le pasan en `ONOS_APPS`, y la interfaz web "
        "(`org.onosproject.gui`) no estaba en la lista. Se activó por REST y se agregó "
        "`gui` a la plantilla.")
    FIG(doc, "15_onos_activar_gui.png",
        "`POST /onos/v1/applications/org.onosproject.gui/active`: la GUI pasa a ACTIVE.")
    E.parrafo(doc,
        "La GUI se abre en el navegador de la PC con un **túnel SSH** a través de la GNS3 "
        "VM, sin necesidad de un escritorio remoto (usuario `onos`, clave `rocks`):")
    E.codigo(doc, [
        "ssh -N -L 8181:132.1.2.1:8181 gns3-capstone",
        "#  -> http://localhost:8181/onos/ui",
    ])
    FIG(doc, "16_onos_gui_login_tunel_ssh.png",
        "Inicio de sesión de ONOS en `localhost:8181`, a través del túnel.", ancho_cm=7)
    FIG(doc, "17_onos_gui_topologia_vacia.png",
        "Topología vacía: ONOS 2.7.0 sin dispositivos todavía.")

    E.seccion(doc, "4.5", "Canal OpenFlow fuera de banda")
    E.parrafo(doc,
        "Como prueba final, el OVS se conecta a ONOS **por la red de gestión**, tal como "
        "quedarán los tres switches SDN en la Capa 1:")
    E.codigo(doc, [
        "ovs-vsctl set bridge br0 protocols=OpenFlow13",
        "ovs-vsctl set-fail-mode br0 secure",
        "ovs-vsctl set-controller br0 tcp:132.1.2.1:6653",
    ])
    FIG(doc, "18_ovs_conectado_a_onos_openflow.png",
        "`is_connected: true` con rol *master*; ONOS registra el dispositivo OF_13 cuyo canal "
        "viene de 132.1.2.11.")
    FIG(doc, "19_onos_gui_1_device_ovs_prueba.png",
        "La GUI muestra el switch y 4 flujos instalados por ONOS (LLDP/BDDP, ARP e IPv4 "
        "hacia el controlador).")

    E.seccion(doc, "4.6", "Resultado de la Capa 0")
    E.tabla(doc, ["Verificación", "Resultado"], [
        ["Imágenes C7200 e IOSvL2 con MD5 correcto", "✔"],
        ["`br-mgmt` + NAT persistentes tras `netplan apply`", "✔"],
        ["Las 6 plantillas arrancan un nodo", "✔"],
        ["Ping a Internet desde un nodo de la red de gestión", "✔ (router, host y NMS)"],
        ["ONOS READY, GUI en la PC por túnel SSH", "✔"],
        ["OVS ↔ ONOS por OpenFlow 1.3 fuera de banda", "✔"],
    ], anchos=[11, 5])


# ------------------------------------------------------------- capítulo 5

def cap5(doc):
    cap(doc, 5, "V", "Capa 1: núcleo IP, dominio SDN y NMS")
    E.parrafo(doc,
        "La Capa 1 monta la topología completa del proyecto, `Capstone-Hibrida`: 22 nodos y 31 "
        "enlaces. El núcleo solo enruta con OSPF (MPLS y RSVP-TE llegan en la Capa 2) y la "
        "zona Sur funciona como L2 plana (se endurece en la Capa 3). Todo lo construye "
        "`build_project.py` por la API de GNS3, en tres pasos: `crear`, `arrancar` y `sdn`.")
    FIG(doc, "40_gns3_topologia_capstone_hibrida.png",
        "Proyecto `Capstone-Hibrida` en la GUI de GNS3 con las cinco zonas dibujadas "
        "(captura de la GUI de escritorio).")

    E.seccion(doc, "5.1", "Hosts con roles")
    E.parrafo(doc,
        "La imagen `capstone-host` pasa a la versión 1.1 con los roles que faltaban. Cada "
        "nodo recibe su rol en la variable `ROL` al crearse:")
    E.tabla(doc, ["Rol", "Nodos", "Qué hace"], [
        ["`usuario`", "usu-N1, usu-N2, usu-S1", "Pide la portada de web-1 o web-2 cada 1–4 s "
         "(timeout 10 s) y publica su tiempo de respuesta en `:9200/metrics`"],
        ["`lento`", "lento-S", "Usuario legítimo con mal enlace (`tc netem`: 300 ms, 256 kbit/s); "
         "además descarga un archivo de 5 MB con 6 conexiones, como un navegador"],
        ["`video-cli`", "vid-N", "Flujo UDP constante de 1 Mbit/s con `iperf3` hacia srv-video"],
        ["`web`", "web-1, web-2", "Apache 2.4.41, 150 workers, `mod_reqtimeout` apagado, "
         "`Timeout` configurable"],
        ["`atacante`", "atk-N", "Sin servicio; el comando `ataque` lanza Slowloris con slowhttptest"],
    ], anchos=[2.4, 3.6, 10])
    FIG(doc, "21_capstone_host_1_1_roles.png",
        "`capstone-host:1.1`: roles nuevos, el comando `ataque` y `prometheus_client`.")

    E.seccion(doc, "5.2", "Núcleo IP con OSPF")
    E.parrafo(doc,
        "El *startup-config* de cada router se escribe por la API antes de encenderlo. "
        "Las interfaces de borde (Gi0/0) son pasivas en OSPF y **la gestión (Gi3/0) no entra a "
        "OSPF**: el plano de datos no conoce la red 132.1.2.0/24.")
    FIG(doc, "22_nucleo_ospf_pe_norte.png",
        "PE-Norte: adyacencias FULL con P1 y PE-Sur; al DC llega por los dos lados del anillo "
        "(ECMP, costo 3).")
    E.parrafo(doc,
        "Además, cada interfaz de borde lleva la ACL `PROTEGE-GESTION`, que descarta todo lo "
        "que un abonado mande hacia la red de gestión. Así un atacante del plano de datos no "
        "llega a ONOS ni a los routers, aunque adivine sus direcciones:")
    E.codigo(doc, [
        "ip access-list extended PROTEGE-GESTION",
        " deny   ip any 132.1.2.0 0.0.0.255",
        " permit ip any any",
        "interface GigabitEthernet0/0",
        " ip access-group PROTEGE-GESTION in",
    ])
    FIG(doc, "25_acl_protege_gestion.png",
        "atk-N no alcanza a ONOS (132.1.2.1) ni a la gestión del router; la ACL cuenta los "
        "descartes.")

    E.seccion(doc, "5.3", "Dominio SDN: ONOS y tres Open vSwitch")
    E.parrafo(doc,
        "`build_project.py sdn` conecta los tres OVS al controlador por la red de gestión, con "
        "OpenFlow 1.3, `fail-mode secure` y un DPID fijo y legible (`…0a01` = acc-N, `…0dc1` y "
        "`…0dc2` = DC):")
    FIG(doc, "23_onos_3_switches_links.png",
        "ONOS ve los 3 switches por sus IP de gestión y los dos enlaces paralelos dc-1 ↔ dc-2 "
        "(cuatro enlaces dirigidos).")
    FIG(doc, "43_onos_gui_topologia_capa1.png",
        "GUI de ONOS (tecla H): dos islas SDN —Norte (acc-N) y DC (dc-1 + dc-2 con dos "
        "enlaces)— unidas por el núcleo IP, que no es OpenFlow (*Topology SCCs: 2*). Los "
        "routers aparecen como hosts (.1). usu-N1 y usu-N2 salen «unknown»: ONOS conoce su MAC "
        "pero no aprendió su IP, porque solo hablan con su gateway.")
    FIG(doc, "24_ping_traceroute_entre_zonas.png",
        "usu-N1 → web-1 cruza PE-Norte → P1 → PE-DC; también hay alcance Sur → DC y "
        "vid-N → srv-video.")
    E.subseccion(doc, "5.3.1", "Un flujo por conexión TCP")
    E.parrafo(doc,
        "Por defecto la app `fwd` de ONOS instala flujos por MAC, que agrupan todo el tráfico "
        "de un host. Para el detector se cambia su configuración por REST para que cada "
        "**conexión TCP** tenga su propio flujo, con sus contadores de bytes y su edad:")
    E.codigo(doc, [
        "POST /onos/v1/configuration/org.onosproject.fwd.ReactiveForwarding",
        '{"matchIpv4Address": "true", "matchTcpUdpPorts": "true", "flowTimeout": "60"}',
    ])
    E.parrafo(doc,
        "`flowTimeout` 60 s es mayor que los 10 s entre cabeceras de Slowloris, así que los "
        "flujos del ataque no caducan mientras dura. La misma captura prueba el **bloqueo "
        "manual**: la app ACL instala la regla de descarte solo en `acc-N`, el switch donde "
        "está conectado el atacante, y usu-N1, en el mismo switch, sigue navegando.")
    FIG(doc, "26_fwd_flujo_por_conexion_y_acl_manual.png",
        "Flujos por conexión en dc-1 y bloqueo manual de 172.20.1.66 con "
        "`POST /onos/v1/acl/rules`.")

    E.seccion(doc, "5.4", "NMS: Prometheus, Grafana y el detector")
    E.parrafo(doc,
        "En el NMS corren Prometheus, Grafana y blackbox-exporter en Docker compose, más dos "
        "servicios de systemd: un exportador de `mod_status` de Apache y el **detector**. "
        "Prometheus mide el servicio desde tres puntos de vista: el servidor (workers), el DC "
        "(sonda HTTP) y los abonados (su tiempo de respuesta real).")
    FIG(doc, "27_nms_stack_y_targets.png",
        "Contenedores del NMS, servicios del host y los 9 objetivos de Prometheus en `up`.")
    E.recuadro(doc, "Incidencia:",
        "La imagen `lusitaniae/apache_exporter` ya no existe en Docker Hub. En su lugar se "
        "escribió `apache_status.py` (40 líneas con `prometheus_client`), que además expone el "
        "*scoreboard* completo de Apache.")
    E.subseccion(doc, "5.4.1", "Grafana y ONOS desde la PC, por la VPN")
    E.parrafo(doc,
        "Las GUI viven en la red de gestión (132.1.2.0/24), que la PC no alcanza. En vez de "
        "un túnel SSH por sesión, la GNS3 VM las publica en **puertos fijos de su dirección de "
        "la VPN** con `socat`: Grafana en `10.99.0.8:3000` y ONOS en `10.99.0.8:8181`. Cada "
        "publicación es una instancia de la unidad `capstone-gui@.service`, que escucha solo en "
        "la IP de la VPN (no en la red interna del servidor) y arranca después de WireGuard.")
    FIG(doc, "28_gui_publicadas_en_vpn.png",
        "`socat` + `capstone-gui@grafana` y `capstone-gui@onos`: escuchan solo en la IP de la VPN.")
    FIG(doc, "44_grafana_tablero_capstone.png",
        "Tablero de Grafana sobre la ventana de los experimentos (20:08–20:35): los tres ataques "
        "(E2, E4 y E4b) se ven en los workers, el tiempo de respuesta de los abonados, la sonda "
        "del DC y las peticiones fallidas. El caudal no muestra el ataque: sus picos son las "
        "descargas de lento-S.")
    FIG(doc, "45_grafana_fila_detector.png",
        "Fila del detector: conexiones low-and-slow por origen frente al umbral N (sube de 40 "
        "a 80 antes de E4b) y los dos bloqueos por ACL (E4 y E4b).")

    E.seccion(doc, "5.5", "Lógica del detector")
    E.parrafo(doc,
        "Cada T segundos el detector lee `GET /onos/v1/flows`, separa los flujos "
        "cliente→servidor (TCP_DST 80) de los de vuelta (TCP_SRC 80) y deduplica la misma "
        "conexión vista en varios switches. Una conexión tiene la **firma low-and-slow** si "
        "cumple las cuatro condiciones:")
    for t in [
        "está **viva**: sus bytes crecieron en los últimos `VIVO` = 25 s;",
        "**sigue goteando datos con la conexión ya vieja**: su último incremento ocurrió con "
        "más de `D` = 20 s de vida;",
        "su tasa media es menor de `R` = 50 B/s;",
        "el servidor **no le ha respondido**: su flujo de vuelta lleva menos de `RESP` = 2000 B.",
    ]:
        E.vineta(doc, t)
    E.parrafo(doc,
        "Si un origen acumula **N o más** conexiones con esa firma, el detector llama a "
        "`POST /onos/v1/acl/rules {srcIp, DENY}`. En modo *observar* solo registra el evento.")
    E.recuadro(doc, "Corrección del diseño:",
        "La primera versión marcaba como lentas conexiones normales ya cerradas: su flujo "
        "sigue 60 s en el switch y, hasta 25 s después de su último byte, parecía vivo con más "
        "de 20 s de edad. La firma correcta no es «vieja y viva», sino «**sigue mandando bytes "
        "cuando ya es vieja**», que una conexión cerrada no hace. Con ese cambio, los usuarios "
        "normales bajaron de 8 conexiones «lentas» a 1.")


# ------------------------------------------------------------- capítulo 6

def cap6(doc):
    cap(doc, 6, "VI", "Capa 1: experimentos E1–E5")
    E.parrafo(doc,
        "Cada experimento lo orquesta `correr.sh` desde la GNS3 VM. Deja el detector en el "
        "modo pedido y sin reglas ACL, marca los instantes de cada fase y, al final, "
        "`experimento.py` consulta Prometheus en esas ventanas y deja un CSV cada 5 s. Las "
        "conexiones TCP abiertas en web-1 se miden aparte con `ss` dentro del contenedor, "
        "porque durante el ataque `mod_status` deja de responder: también necesita un worker.")
    E.tabla(doc, ["Exp.", "Ataque", "Detector", "Qué mide"], [
        ["E1", "—", "observar", "Línea base: tiempos normales y ruido del detector"],
        ["E2", "Slowloris 400 conexiones, 240 s", "observar", "Impacto sin defensa"],
        ["E3", "(el de E2)", "observar", "Tiempo hasta la detección"],
        ["E4", "igual que E2", "bloquear", "Mitigación y recuperación (Apache `Timeout` 60 s)"],
        ["E4b", "igual que E2", "bloquear, N = 80", "Recuperación con `Timeout` 20 s"],
        ["E5", "(flujos grabados en E2)", "reproducción", "Barrido de N, D y T; falsos positivos"],
    ], anchos=[1.3, 4.7, 3, 7])

    E.seccion(doc, "6.1", "E1: línea base")
    FIG(doc, "29_e1_linea_base.png",
        "Tres minutos sin ataque: abonados del Norte en ~0,1 s, lento-S en 1,6 s, cero fallos y "
        "como máximo 3 conexiones «lentas» por origen (lento-S).")

    E.seccion(doc, "6.2", "E2 y E3: ataque sin defensa y tiempo de detección")
    E.parrafo(doc,
        "`atk-N` lanza Slowloris (`slowhttptest -H -c 400 -r 50 -i 10`) contra web-1. En "
        "menos de 20 s los 150 workers quedan ocupados leyendo cabeceras que nunca terminan, "
        "y las peticiones de **todos** los abonados a web-1 caducan a los 10 s. web-2 no se ve "
        "afectado.")
    FIG(doc, "30_e2_ataque_sin_defensa.png",
        "Resumen de E2 por fase: tiempos de 10 s (timeout) en los cuatro abonados durante el "
        "ataque; el detector marca 400 conexiones lentas del atacante.")
    FIG(doc, "31_e2_tcp_web1_y_caudal_atacante.png",
        "Conexiones TCP establecidas en web-1:80 (~411 durante el ataque, 6 después) y "
        "parámetros del ataque.")
    E.parrafo(doc,
        "Con los flujos grabados se midió el caudal del atacante: **33 kbit/s** de cliente a "
        "servidor para tumbar el servicio, ocho veces menos que el enlace de 256 kbit/s del "
        "usuario `lento-S`. Un monitor de caudal o de interfaces no lo distingue del tráfico "
        "normal; por eso el detector mira **conexiones**, no volumen.")
    E.parrafo(doc,
        "**E3:** en modo observar, el detector identificó a 172.20.1.66 **30 s** después del "
        "inicio del ataque, con 332 conexiones lentas de 406 vivas. Esos 30 s salen de la edad "
        "mínima D = 20 s, más el intervalo de cabeceras (10 s) y el sondeo de estadísticas.")
    FIG(doc, "42_grafica_detector_e2.png",
        "Señal del detector en E2: el atacante pasa de 0 a 400 conexiones lentas; el máximo "
        "entre los orígenes legítimos no pasa de 34.", carpeta=os.path.join(AQUI, "capturas_raw"))

    E.seccion(doc, "6.3", "E4 y E4b: mitigación y recuperación")
    E.parrafo(doc,
        "Con el detector en modo bloquear, el ataque se corta a los **29,5 s**: ONOS instala "
        "el descarte en acc-N y ningún origen legítimo es bloqueado. Pero el servicio no se "
        "recupera al instante. Las conexiones abiertas en web-1 bajan **por escalones** de "
        "~150 (figura 6.6) y tardan ~3 min en normalizarse.")
    FIG(doc, "32_e4_ataque_con_bloqueo.png",
        "E4: evento `bloqueo` a los 29,5 s y conexiones TCP en web-1 cada 15 s "
        "(410 → 267 → 188 → 119 → 57 → 7).")
    E.parrafo(doc,
        "La explicación está en el servidor. Apache tiene 150 workers y el resto de las 400 "
        "conexiones del ataque espera en la cola del *kernel*. Tras el bloqueo el atacante "
        "ya no manda nada, pero Apache no lo sabe: cada tanda de 150 conexiones tarda un "
        "`Timeout` en caducar, y recién entonces acepta la siguiente:")
    E.codigo(doc, [
        "recuperación ≈ techo(conexiones del ataque / workers) × Timeout",
        "E4  (Timeout 60 s): techo(400 / 150) × 60 s = 3 × 60 s = 180 s   (medido: ~200 s tras el bloqueo)",
        "E4b (Timeout 20 s): techo(400 / 150) × 20 s = 3 × 20 s =  60 s   (medido: ~92 s tras el bloqueo)",
    ])
    E.parrafo(doc,
        "E4b confirma la tendencia: con `Timeout` 20 s (aún mayor que los 10 s entre cabeceras "
        "del ataque, que por eso sigue funcionando igual) la **mediana del tiempo de respuesta "
        "durante la fase de ataque baja de 10 s a 0,11 s**. Conclusión de diseño: la red "
        "detecta y corta el ataque, pero el tiempo que tarda el servicio en recuperarse lo "
        "fija la configuración del servidor. Las dos defensas se complementan.")
    FIG(doc, "41_grafica_impacto_e2_e4_e4b.png",
        "Arriba: peor tiempo de respuesta entre los abonados. Abajo: conexiones TCP abiertas en "
        "web-1. Franja gris = ataque en curso; línea discontinua = bloqueo. En E2 la medición "
        "de conexiones empezó a los 65 s.", carpeta=os.path.join(AQUI, "capturas_raw"))

    E.seccion(doc, "6.4", "E5: umbrales y falsos positivos")
    E.parrafo(doc,
        "Repetir el ataque para cada combinación de parámetros tomaría horas. En su lugar, el "
        "detector **graba cada ciclo de flujos** y `replay.py` vuelve a pasar los 91 ciclos de "
        "E2 por la misma función `evaluar()` del servicio, con 45 combinaciones de N, D y T. "
        "Para T > 5 s se toma una de cada k muestras.")
    FIG(doc, "33_e5_barrido_umbrales.png",
        "Barrido (extracto N = 40 y 80): tiempo de detección, máximo de conexiones lentas de un "
        "origen legítimo y falsos positivos.")
    E.parrafo(doc, "Resultados:")
    for t in [
        "**Bajo ataque, los clientes legítimos también parecen lentos.** Sus peticiones "
        "abortadas reintentan el cierre (FIN con *backoff*) más allá de los 20 s. La sonda del "
        "NMS llegó a 34 conexiones «lentas», cerca del N = 40 inicial.",
        "**N = 80, D = 20 s, T = 5 s** detecta igual de rápido (30 s), sin falsos positivos y "
        "con un margen de 2,3× sobre el peor legítimo. El atacante supera las 330. Es el punto "
        "de operación elegido y el que se validó en vivo en E4b.",
        "D = 40 s baja el máximo legítimo a 21, a cambio de detectar a los 45 s.",
        "Con T = 30 s el detector se degrada (máximo legítimo de 103 a 111): el sondeo queda "
        "más espaciado que la ventana VIVO = 25 s y las conexiones parecen muertas entre dos "
        "lecturas. Regla: **VIVO ≥ T + intervalo de cabeceras**.",
        "**lento-S, el usuario legítimo lento, nunca pasó de 7 conexiones lentas** en ningún "
        "experimento: tiene pocas conexiones largas y además recibe datos del servidor.",
    ]:
        E.vineta(doc, t)

    E.seccion(doc, "6.5", "Resumen de la Capa 1")
    E.tabla(doc, ["Indicador", "Sin defensa (E2)", "Detector (E4b)"], [
        ["Tiempo de respuesta de los abonados durante el ataque (mediana)", "10 s (timeout)", "0,11 s"],
        ["Tiempo hasta detectar / bloquear", "30 s (solo observa)", "29,5 s"],
        ["Caudal del atacante", "33 kbit/s", "bloqueado en acc-N"],
        ["Falsos positivos (lento-S, usuarios, NMS)", "—", "0"],
        ["Servicio normal tras el bloqueo", "—", "~92 s (`Timeout` 20 s)"],
    ], anchos=[8, 4, 4])


# -------------------------------------------------------------- referencias

def cap7(doc):
    cap(doc, 7, "VII", "Capa 2: MPLS, RSVP-TE y SNMPv3")
    E.parrafo(doc,
        "La Capa 2 convierte el núcleo OSPF en un núcleo de operador. Se agregan cuatro "
        "piezas: **MPLS con LDP** en el anillo, **ingeniería de tráfico con RSVP-TE** para "
        "garantizar el ancho de banda del video, un **tramo estrecho** de 2 Mbit/s que hace "
        "visible la congestión y la **gestión por SNMPv3** con traps hacia el NMS. Todo sale "
        "de `build_project.py capa2`, que aplica la configuración en caliente por consola y "
        "reescribe el *startup-config* de cada router por la API.")

    E.seccion(doc, "7.1", "MPLS con LDP en el anillo")
    E.codigo(doc, [
        "mpls label protocol ldp",
        "mpls ldp router-id Loopback0 force",
        "interface GigabitEthernet1/0          ! y Gi2/0: los dos enlaces del anillo",
        " mpls ip",
    ])
    FIG(doc, "50_mpls_ldp_vecinos_y_lfib.png",
        "PE-Norte: MPLS en Gi1/0 y Gi2/0, sesiones LDP operativas con P1 (10.255.255.2) y "
        "PE-Sur (10.255.255.4) y tabla de etiquetas. La /32 de srv-video sale por el túnel "
        "([T]).")

    E.seccion(doc, "7.2", "Costos OSPF y tramo estrecho")
    E.parrafo(doc,
        "Para que la ingeniería de tráfico tenga sentido se fuerza un conflicto. Los costos "
        "OSPF hacen que el IGP prefiera ir de PE-Norte a PE-DC **por PE-Sur** (5 + 5 = 10) y no "
        "por P1 (10 + 10 = 20). Ese camino incluye el tramo PE-Sur ↔ PE-DC, limitado a "
        "**2 Mbit/s** con *shaping* en ambos sentidos. Así, todo el tráfico normal (y el "
        "ataque de la Capa 1) se apretuja en el tramo estrecho, mientras la ruta por P1 queda "
        "libre.")
    E.tabla(doc, ["Enlace", "Costo OSPF", "Capacidad"], [
        ["PE-Norte ↔ P1 · P1 ↔ PE-DC", "10", "1 Gbit/s"],
        ["PE-Norte ↔ PE-Sur", "5", "1 Gbit/s"],
        ["PE-Sur ↔ PE-DC", "5", "**2 Mbit/s** (`shape average 2000000`)"],
    ], anchos=[6, 3, 7])
    FIG(doc, "51_ospf_costos_y_traceroute_etiquetas.png",
        "Costos por interfaz, ruta OSPF al DC por PE-Sur (métrica 11) y traceroute desde "
        "PE-Norte con la etiqueta MPLS 22 en el primer salto.")
    FIG(doc, "52_shaping_tramo_estrecho.png",
        "PE-DC Gi2/0: política `ESTRECHO-2M` con *shaping* a 2 Mbit/s y su cola de 64 "
        "paquetes, ya con descartes.")

    E.seccion(doc, "7.3", "Túneles RSVP-TE para el video")
    E.parrafo(doc,
        "El video (vid-N → srv-video, 1 Mbit/s) necesita ancho de banda garantizado. Se crea "
        "un túnel MPLS-TE en cada sentido con **ruta explícita por P1** y **1,5 Mbit/s "
        "reservados con RSVP** en cada salto. Como respaldo queda una opción dinámica (CSPF). "
        "El video entra al túnel con una ruta estática /32, **sin `autoroute`**: solo el "
        "video usa el túnel y el resto del tráfico sigue al IGP.")
    E.codigo(doc, [
        "ip explicit-path name VIA-P1 enable",
        " next-address 10.0.12.2",
        " next-address 10.0.23.2",
        "interface Tunnel0",
        " ip unnumbered Loopback0",
        " tunnel destination 10.255.255.3",
        " tunnel mode mpls traffic-eng",
        " tunnel mpls traffic-eng bandwidth 1500",
        " tunnel mpls traffic-eng path-option 1 explicit name VIA-P1",
        " tunnel mpls traffic-eng path-option 2 dynamic",
        "ip route 172.20.100.20 255.255.255.255 Tunnel0",
    ])
    E.parrafo(doc,
        "Además: `mpls traffic-eng tunnels` (global y en las interfaces del anillo), "
        "`ip rsvp bandwidth` (100 Mbit/s en los enlaces de 1 Gbit/s y 2 Mbit/s en el tramo "
        "estrecho) y, en OSPF, `mpls traffic-eng router-id Loopback0` y "
        "`mpls traffic-eng area 0`, para que OSPF difunda el ancho de banda disponible.")
    FIG(doc, "53_tuneles_rsvp_te.png",
        "Tunnel0 *up/up* por la opción explícita (P1). El *Shortest Unconstrained Path* "
        "muestra que el IGP iría por PE-Sur. RSVP reservó 1500 kbit/s en cada sentido.")
    FIG(doc, "54_traceroute_video_vs_resto.png",
        "Desde la misma zona, el tráfico web va por PE-Sur (10.0.14.2) y el video por P1 "
        "(10.0.12.2) dentro del túnel.")

    E.seccion(doc, "7.4", "T1 y T2: video con y sin ingeniería de tráfico")
    E.parrafo(doc,
        "Primero se comprobó que Dynamips no es el cuello de botella: por el camino de P1 "
        "pasan 4 Mbit/s UDP sin pérdida, y el tramo estrecho entrega 1,96 Mbit/s. En cada "
        "corrida (`te.sh`), el video de 1 Mbit/s arranca primero y 3 s después usu-N2 inyecta "
        "**3 Mbit/s UDP** hacia web-2, que el IGP también manda por el tramo estrecho. En T1 "
        "se quitan las /32 hacia los túneles, así que el video sigue al IGP; en T2 va por el "
        "túnel. Se hicieron tres corridas de cada uno.")
    FIG(doc, "57_t1_video_sin_te.png",
        "T1, sin ingeniería de tráfico: el video comparte el tramo de 2 Mbit/s con la carga y "
        "pierde paquetes en las tres corridas.")
    FIG(doc, "58_t2_video_con_te.png",
        "T2, con el túnel: el video va por P1 con su reserva y no pierde ningún paquete, "
        "aunque el tramo estrecho siga saturado.")
    E.tabla(doc, ["", "T1 (sin TE)", "T2 (con TE)"], T_TABLA, anchos=[6, 5, 5])
    E.recuadro(doc, "Incidencia de método:",
        "En la primera versión del experimento la carga arrancaba antes que el video. El "
        "canal de control TCP de iperf3 se negociaba entonces por el tramo ya saturado y, a "
        "veces, la prueba del video no llegaba a correr (una corrida dio un engañoso 0 %). "
        "Ahora el video arranca primero y la congestión llega con el flujo ya en curso, que es "
        "además el caso realista.")

    E.seccion(doc, "7.5", "SNMPv3 y traps")
    E.parrafo(doc,
        "Los routers se gestionan solo por su interfaz Gi3/0 de gestión y solo con "
        "**SNMPv3 authPriv** (SHA + AES-128). Una ACL limita el acceso al NMS (132.1.2.5) y "
        "el *engineID* de cada router es fijo, para que el receptor de traps pueda descifrarlos:")
    E.codigo(doc, [
        "access-list 99 permit 132.1.2.5",
        "snmp-server engineID local 800000090300000000000101      ! ...0102, 0103, 0104",
        "snmp-server group CAPSTONE v3 priv access 99",
        "snmp-server user nms CAPSTONE v3 auth sha ******** priv aes 128 ********",
        "snmp-server trap-source GigabitEthernet3/0",
        "snmp-server enable traps snmp linkdown linkup",
        "snmp-server host 132.1.2.5 version 3 priv nms",
    ])
    E.parrafo(doc,
        "En el NMS, `snmp_exporter` combina su módulo `if_mib` con las credenciales v3 "
        "(`snmp/auth.yml`) y Prometheus consulta los cuatro routers cada 15 s. `snmptrapd` "
        "tiene un usuario por *engineID* y registra los traps en `/var/log/snmptraps.log`. En "
        "Grafana se agregó la fila «Núcleo» (tráfico y estado de los enlaces del anillo y de "
        "los túneles).")
    FIG(doc, "55_snmpv3_routers_y_exporter.png",
        "Usuario v3 con SHA/AES-128 en P1; `snmpget` con la clave correcta responde y con una "
        "clave errónea falla la autenticación; los 4 routers en `up` en Prometheus.")

    E.seccion(doc, "7.6", "S1: falla de un enlace bajo el túnel")
    E.parrafo(doc,
        "Con el video en curso se apaga Gi1/0 de PE-Norte, primer salto de Tunnel0 "
        "(`s1.sh`). El router envía el trap *linkDown* al NMS y Tunnel0 abandona la ruta "
        "explícita para pasar a su opción dinámica, calculada por CSPF sobre los enlaces con "
        "ancho de banda RSVP suficiente: el camino por PE-Sur, cuyo tramo estrecho tiene "
        "2 Mbit/s reservables.")
    FIG(doc, "59_s1_falla_enlace_tunel.png", S1_PIE)
    for t in S1_PUNTOS:
        E.vineta(doc, t)

    E.seccion(doc, "7.7", "Resumen de la Capa 2")
    E.tabla(doc, ["Verificación", "Resultado"], [
        ["LDP operativo en los 4 enlaces del anillo", "✔ (etiquetas en el traceroute)"],
        ["El IGP prefiere el camino por PE-Sur; tramo estrecho de 2 Mbit/s", "✔ 1,96 Mbit/s medidos"],
        ["Túneles RSVP-TE por P1 con 1,5 Mbit/s reservados", "✔ Tunnel0 y Tunnel1 up/up"],
        ["Video protegido bajo congestión (T1 → T2)", T_RESUMEN],
        ["SNMPv3 authPriv + traps v3", "✔ 4 routers en Prometheus, linkDown/linkUp en el NMS"],
        ["Falla bajo el túnel (S1)", S1_RESUMEN],
    ], anchos=[9, 7])


# resultados medidos (se completan al cerrar los experimentos)
T_TABLA = [
    ["Camino del video", "PE-Sur (tramo de 2 Mbit/s)", "P1 (Tunnel0, 1,5 Mbit/s RSVP)"],
    ["Pérdida del video (3 corridas)", "50,1 % · 49,0 % · 45,3 %  (media 48,1 %)", "0 % · 0 % · 0 %"],
    ["Jitter del video", "2,8 – 3,8 ms", "2,4 – 4,0 ms"],
    ["Carga recibida por web-2 (de 3 Mbit/s)", "1,45 – 1,50 Mbit/s", "1,87 – 1,89 Mbit/s"],
]
T_RESUMEN = "✔ pérdida del video 48 % → 0 %"
S1_PIE = ("S1: trap linkDown de PE-Norte Gi1/0 recibido y descifrado por snmptrapd; Tunnel0 "
          "pasa a la opción dinámica (10.0.14.2 → 10.0.34.1, por PE-Sur); el video pierde 44 "
          "paquetes, todos en un mismo segundo; al restaurar, el túnel vuelve a P1.")
S1_PUNTOS = [
    "**Corte del video: ~0,5 s.** 44 paquetes de 5180 (0,85 %), todos en el segundo 22–23, "
    "justo después del *shutdown* (seg. 20). El resto de los 60 s, sin pérdida. (La "
    "consulta por consola tarda ~8 s en *ver* el cambio de estado; ese tiempo es del "
    "sondeo, no del corte.)",
    "**Gestión:** el trap SNMPv3 *linkDown* (OID 1.3.6.1.6.3.1.1.5.3, «GigabitEthernet1/0 "
    "administratively down») llega cifrado al NMS por la red de gestión, que no se ve "
    "afectada por la falla del plano de datos.",
    "**Restauración:** con el enlace de vuelta, `mpls traffic-eng reoptimize` devuelve "
    "Tunnel0 a su ruta explícita por P1 (sin reoptimizar, IOS esperaría hasta 1 h).",
    "Tras la falla, el video viaja por el tramo estrecho, pero con su reserva RSVP de "
    "1,5 Mbit/s de los 2 disponibles: el CSPF solo eligió ese camino porque aún tenía "
    "ancho de banda reservable.",
]
S1_RESUMEN = "✔ trap linkDown + túnel por la opción dinámica; corte del video ~0,5 s"


def cap8(doc):
    cap(doc, 8, "VIII", "Capa 3: zona Sur L2 endurecida y auditada")
    E.parrafo(doc,
        "La zona Sur representa la parte del operador que todavía no migró a SDN: un switch "
        "L2 clásico (**sw-Sur**, IOSvL2) con tres abonados detrás. El sílabo pide una red "
        "**auditada en Capa 2**, así que la capa se trabaja como una auditoría: primero se "
        "atacó el switch con su configuración de fábrica (**línea base**), después se aplicó "
        "el endurecimiento con `build_project.py capa3` y se repitieron los mismos ataques. "
        "El script `auditoria_l2.py` lanza cada ataque desde atk-L2, toma la evidencia del "
        "switch, de la víctima y del gateway, y arma la tabla *control → evidencia → "
        "resultado*.")
    E.tabla(doc, ["Puerto", "Conecta a", "VLAN", "Endurecimiento"], [
        ["Gi0/0", "PE-Sur Gi0/0 (uplink)", "10", "DAI *trusted*, Root Guard, LLDP activo"],
        ["Gi0/1 – Gi0/3", "usu-S1, lento-S, atk-L2", "10",
         "port-security (1 MAC *sticky*, *restrict*), PortFast + BPDU Guard, sin LLDP/CDP, "
         "DAI *untrusted* (15 pps)"],
        ["Gi1/0", "S-MGMT", "99", "SVI de gestión 132.1.2.25, SNMPv3"],
        ["Gi1/1 – Gi1/3", "—", "999", "apagados"],
    ], anchos=[2.5, 4, 1.5, 8])

    E.seccion(doc, "8.1", "Hallazgo de la línea base")
    E.parrafo(doc,
        "Con la configuración de fábrica, **todos los puertos del sw-Sur estaban en la "
        "VLAN 1**, incluido Gi1/0, que va al switch de gestión. Es decir, la LAN de abonados "
        "del Sur y el plano de gestión eran **un solo dominio de difusión**. Bastó con que "
        "atk-L2 se pusiera una dirección 132.1.2.x para llegar directo, por Capa 2, a la API "
        "REST de ONOS (HTTP 200), sin pasar por ningún router ni por la ACL "
        "`PROTEGE-GESTION` de los PE. Este ataque (A0) no estaba en el plan original: salió "
        "al auditar la línea base, y es el más grave de todos porque entrega el "
        "controlador SDN.")
    E.tabla(doc, ["#", "Ataque", "Línea base", "Endurecido"], AUD_TABLA, anchos=[1, 6.5, 4.5, 4.5])

    E.seccion(doc, "8.2", "VLAN y gestión fuera de banda")
    E.codigo(doc, [
        "vlan 10", " name SUR-DATOS", "vlan 99", " name GESTION",
        "interface range GigabitEthernet0/0 - 3", " switchport mode access",
        " switchport access vlan 10", " switchport nonegotiate",
        "interface GigabitEthernet1/0", " switchport access vlan 99",
        "interface Vlan99", " ip address 132.1.2.25 255.255.255.0",
        "ip default-gateway 132.1.2.254",
    ])
    FIG(doc, "70_sw_sur_vlans_puertos_gestion.png",
        "VLAN 10 para los abonados y el uplink, VLAN 99 solo para la gestión, puertos sin uso "
        "apagados en la VLAN 999 y la SVI de gestión alcanzando al NMS.")

    E.seccion(doc, "8.3", "Dynamic ARP Inspection con ACL estática")
    E.parrafo(doc,
        "En la zona no hay DHCP, así que DAI no tiene tabla de *snooping* para validar. Se usa "
        "una **ACL ARP estática** con los pares IP–MAC legítimos. `build_project.py` no los "
        "escribe a mano: las MAC de los hosts salen de la propiedad `mac_address` de cada "
        "nodo Docker en GNS3, que es fija, y la del gateway se lee en vivo de PE-Sur. El "
        "uplink es de confianza; los puertos de acceso no.")
    E.codigo(doc, [
        "arp access-list ARP-SUR",
        " permit ip host 172.20.2.1 mac host ca04.56ae.0008     ! PE-Sur",
        " permit ip host 172.20.2.11 mac host 0242.9fc8.6c00    ! usu-S1  (y lento-S, atk-L2)",
        "ip arp inspection vlan 10",
        "ip arp inspection filter ARP-SUR vlan 10 static",
        "ip arp inspection validate src-mac dst-mac ip",
        "interface GigabitEthernet0/0", " ip arp inspection trust",
    ])
    FIG(doc, "71_sw_sur_dai_acl_estatica.png",
        "ACL ARP-SUR, DAI activo en la VLAN 10 con ACL estática y validaciones, y el estado "
        "de confianza por puerto.")

    E.seccion(doc, "8.4", "STP: raíz fija, BPDU Guard y Root Guard")
    E.codigo(doc, [
        "spanning-tree mode rapid-pvst",
        "spanning-tree vlan 1,10,99 priority 4096",
        "interface range GigabitEthernet0/1 - 3",
        " spanning-tree portfast edge", " spanning-tree bpduguard enable",
        "interface GigabitEthernet0/0", " spanning-tree guard root",
        "errdisable recovery cause bpduguard", "errdisable recovery interval 30",
    ])
    FIG(doc, "72_sw_sur_stp_raiz_bpduguard.png",
        "sw-Sur es la raíz de la VLAN 10 (prioridad 4096 + 10), los puertos de acceso son "
        "*edge* con BPDU Guard, el uplink tiene Root Guard y la recuperación automática es de "
        "30 s.")

    E.seccion(doc, "8.5", "Port-security y LLDP solo en el uplink")
    E.parrafo(doc,
        "Cada puerto de acceso admite **una sola MAC**, aprendida como *sticky* (queda en la "
        "configuración guardada). Se eligió el modo **restrict**, no *shutdown*: las tramas "
        "con otra MAC se descartan y se cuentan, pero el abonado legítimo sigue conectado. "
        "LLDP corre en el switch para el inventario del uplink, pero en los puertos de "
        "acceso no se envía ni se recibe.")
    FIG(doc, "73_sw_sur_port_security_lldp.png",
        "Port-security en restrict con una MAC sticky por puerto; LLDP con Tx/Rx apagados en "
        "Gi0/3 y sin vecinos.")
    E.recuadro(doc, "Limitación de la imagen:",
        "IOSvL2 no emula `storm-control` ni los traps `port-security` y `errdisable`. Para no "
        "perder esos eventos en el NMS, el switch envía sus mensajes de *syslog* de nivel "
        "*warnings* o más grave como traps SNMPv3 (`snmp-server enable traps syslog`). Así "
        "llegan BPDU Guard, las violaciones de port-security y los descartes de DAI.")

    E.seccion(doc, "8.6", "Ataques contra el switch endurecido")
    E.parrafo(doc,
        "Los ataques salen del comando `ataque-l2` (Scapy), que se agregó a la imagen "
        "`capstone-host`. A2 reutiliza la BPDU del script de la Tarea 03 y A3 la idea de la "
        "inyección LLDP de la PC01. El orden importa: A2 va al final porque deja Gi0/3 en "
        "*err-disable* durante 30 s.")
    FIG(doc, "74_a0_a1_gestion_y_arp_spoofing.png",
        "A0: atk-L2 ya no alcanza a ONOS. A1: de 20 respuestas ARP falsas, DAI descarta las 20 "
        "(ACL Drops); usu-S1 sigue viendo al gateway con su MAC real y PE-Sur ve a usu-S1 con "
        "la suya.")
    FIG(doc, "75_a3_a4_lldp_y_mac_flooding.png",
        "A3: el vecino falso no aparece (el puerto ni siquiera procesa la trama LLDP). A4: "
        "3000 MAC aleatorias en 8,4 s; la tabla de la VLAN 10 no crece y port-security "
        "cuenta 3000 violaciones.")
    FIG(doc, "76_a2_bpdu_guard_y_trap.png",
        "A2: con la primera BPDU, Gi0/3 pasa a *err-disabled* (bpduguard); la raíz sigue siendo "
        "sw-Sur; el NMS recibe el trap BLOCK_BPDUGUARD y el puerto vuelve solo a los 30 s.")

    E.seccion(doc, "8.7", "Gestión del sw-Sur por SNMPv3")
    E.parrafo(doc,
        "El switch se gestiona igual que los routers: SNMPv3 authPriv con su propio "
        "*engineID* (`…0105`), ACL 99 hacia el NMS y traps hacia 132.1.2.5. En el NMS se "
        "agregó el usuario v3 de ese *engineID* a `snmptrapd` y el target a Prometheus.")
    FIG(doc, "77_sw_sur_snmpv3_prometheus.png",
        "`snmpget` v3 al sw-Sur por la red de gestión y los cinco equipos del plano SNMP en "
        "`up` en Prometheus.")

    E.seccion(doc, "8.8", "Resumen de la Capa 3")
    E.tabla(doc, ["Verificación", "Resultado"], [
        ["usu-S1 navega hacia web-1 cruzando el núcleo", "✔ HTTP 200"],
        ["Abonados del Sur aislados del plano de gestión (A0)", "✔ ONOS inalcanzable desde atk-L2"],
        ["A1 – A4 en la línea base", "✘ los cuatro ataques tuvieron efecto"],
        ["A1 – A4 con el switch endurecido", "✔ los cuatro frenados, con evidencia en el switch"],
        ["Eventos de Capa 2 en el NMS", "✔ traps SNMPv3 de BPDU Guard / err-disable"],
        ["Persistencia", "✔ tras reiniciar el sw-Sur, la auditoría da el mismo resultado"],
    ], anchos=[9, 7])
    FIG(doc, "40.1_gns3_topologia_capstone_hibrida.png",
        "`Capstone-Hibrida` al cerrar la Capa 3, en la GUI de GNS3: costos OSPF 5/10, túneles "
        "RSVP-TE por P1, tramo estrecho de 2 Mbit/s y los controles L2 del sw-Sur con su SVI "
        "de gestión .25.")


AUD_TABLA = [
    ["A0", "Salto al plano de gestión (IP 132.1.2.x → API de ONOS)",
     "HTTP 200: controlador expuesto", "HTTP 000 (VLAN 10 ≠ VLAN 99)"],
    ["A1", "ARP spoofing / MiTM entre usu-S1 y el gateway",
     "víctima y gateway envenenados con la MAC del atacante", "DAI descarta todas las respuestas falsas"],
    ["A2", "BPDU de prioridad 0 (root falso)",
     "el atacante pasa a ser la raíz de STP", "BPDU Guard: Gi0/3 en err-disable; raíz intacta"],
    ["A3", "Inyección LLDP (vecino «CORE-FALSO»)",
     "el vecino falso aparece en el inventario", "sin vecino falso (LLDP apagado en acceso)"],
    ["A4", "MAC flooding (3000 MAC aleatorias)",
     "tabla MAC de 14 a 3014 entradas", "tabla sin cambios; 3000 violaciones"],
]


def referencias(doc):
    cap(doc, 9, "IX", "Referencias")
    for t in [
        "Díaz Ataucuri, D. (2026). *Redes Definidas por Software: Ubuntu 20.04.6 — RYU, "
        "ODL y ONOS*, versión 3.0. FIEE-UNMSM.",
        "Open Networking Foundation. *ONOS 2.7 documentation* y *ONOS Docker image*.",
        "GNS3 Technologies. *GNS3 API v2 documentation* y *GNS3 VM*.",
        "Canonical. *cloud-init documentation*: NoCloud datasource y *network-config* v2.",
        "The Linux Foundation. *Open vSwitch documentation*: `ovs-vsctl`.",
        "Shekyan, S. *slowhttptest* — Application Layer DoS attack simulator (Slowloris, -H).",
        "The Apache Software Foundation. *Apache HTTP Server 2.4*: `Timeout`, `mod_status`, "
        "`mod_reqtimeout`, `MaxRequestWorkers`.",
        "Cisco Systems. *MPLS Traffic Engineering and Enhancements* y *MPLS Label "
        "Distribution Protocol*, IOS 12.4T Configuration Guide.",
        "Awduche, D. et al. (2001). *RSVP-TE: Extensions to RSVP for LSP Tunnels*. RFC 3209.",
        "Blumenthal, U. y Wijnen, B. (2002). *User-based Security Model (USM) for SNMPv3*. "
        "RFC 3414.",
        "Cisco Systems. *Catalyst Switch Software Configuration Guide*: Dynamic ARP "
        "Inspection, Port Security, STP PortFast/BPDU Guard/Root Guard y LLDP.",
        "IEEE (2016). *802.1AB-2016 — Station and Media Access Control Connectivity Discovery "
        "(LLDP)*.",
    ]:
        E.vineta(doc, t, tam=10)


def main():
    doc = Document()
    E.preparar(doc, "GUÍA DE LABORATORIO: Capstone MPLS + SDN — instalación",
               "Redes de Banda Ancha · FIEE-UNMSM")
    E.sin_encabezado_primera(doc)
    portada(doc)
    E.indice(doc)
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    for c in (cap1, cap2, cap3, cap4, cap5, cap6, cap7, cap8, referencias):
        c(doc)
    doc.save(SALIDA)
    print(f"{os.path.basename(SALIDA)}  ·  {os.path.getsize(SALIDA)/1024:.0f} KB")


if __name__ == "__main__":
    main()
