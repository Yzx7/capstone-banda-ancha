#!/usr/bin/env python3
"""Prepara capturas_doc/ para la guía: capturas_raw/ + recuadros rojos.

- Capturas de consola (las que tienen .txt): se vuelven a dibujar desde la salida
  real con tools/term.py, marcando las líneas que casan con los regex de MARCAS.
- Capturas gráficas (solo .png, p. ej. el navegador): se copian y, si tienen
  CAJAS, se les dibuja un recuadro en fracciones (x, y, ancho, alto) de la imagen.

    python anotar_capturas.py
"""
import os
import sys

from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(AQUI, "capturas_raw")
DOC = os.path.join(AQUI, "capturas_doc")
sys.path.insert(0, os.path.join(AQUI, "..", "tools"))
import term  # noqa: E402

MARCAS = {
    "01_proxmox_qm_start_110": [r"^(memory|balloon|cpuunits): ", r"^status: running"],
    "02_imagenes_c7200_iosvl2_md5": [r"^[0-9a-f]{32}  "],
    "03_netplan_br_mgmt": [r"^\s+(br-mgmt:|addresses: \[132)", r"^br-mgmt "],
    "04_nat_br_mgmt_systemd": [r"^active$", r"MASQUERADE$", r"br-mgmt -j ACCEPT"],
    "05_docker_pull_ovs_onos_ubuntu": [r"^(gns3/openvswitch|onosproject/onos|ubuntu) "],
    "06_docker_build_capstone_host": [r"^Server version: Apache/2\.4\.41", r"^slowhttptest,",
                                      r"^scapy "],
    "07_nms_imagen_jammy_y_seed": [r"^virtual size: 12 GiB", r"seed-nms\.iso$"],
    "08_plantillas_api_rest": [r"^(dynamips|qemu|docker)\s+\S+\s+[0-9a-f-]{36}$"],
    "09_red_gestion_tap_y_pings": [r"^gns3tap", r"0% packet loss$"],
    "10_r_prueba_c7200_internet": [r"^GigabitEthernet3/0 .*up\s+up", r"^Success rate is 100"],
    "11_sw_prueba_iosvl2_svi": [r"^Vlan1 .*up\s+up", r"^Success rate is 100"],
    "12_ovs_y_host_docker": [r"inet 132\.1\.2\.11", r"^puertos de br0", r"^HTTP/2 200",
                             r" 0% packet loss"],
    "13_onos_docker_ready_apps": [r'"status": "READY"', r"apps ACTIVE"],
    "15_onos_activar_gui": [r" ACTIVE$"],
    "18_ovs_conectado_a_onos_openflow": [r"^is_connected\s+: true", r"^of:.*OF_13"],
    "21_capstone_host_1_1_roles": [r"^(lento|usuario|video-cli)\.(sh|py)$", r"prometheus_client OK", r"ataque$"],
    "22_nucleo_ospf_pe_norte": [r"FULL/", r"^O\s+172\.20\.100\.0", r"\[110/3\] via 10\.0\.12\.2"],
    "23_onos_3_switches_links": [r"^of:0+(a01|dc1|dc2) available=True"],
    "24_ping_traceroute_entre_zonas": [r"^ [1-4]  ", r" 0% packet loss"],
    "25_acl_protege_gestion": [r"100% packet loss", r"10 deny ip any 132\.1\.2\.0"],
    "26_fwd_flujo_por_conexion_y_acl_manual": [r"^[0-9]+ flujos hacia TCP/80", r"^of:0+a01 org\.onosproject\.acl",
                                                r"atk-N -> web-1: HTTP 000", r"usu-N1 -> web-1: HTTP 200"],
    "27_nms_stack_y_targets": [r"^up\s+"],
    "29_e1_linea_base": [r"^t_respuesta", r"^lentos +172\.20\.2\.12"],
    "30_e2_ataque_sin_defensa": [r"^t_respuesta", r"^lentos +172\.20\.1\.66", r"detectado_sin_bloqueo"],
    "31_e2_tcp_web1_y_caudal_atacante": [r"^\d+ \d+ \d+", r"connections"],
    "32_e4_ataque_con_bloqueo": [r"^lentos +172\.20\.1\.66", r'"evento": "bloqueo"', r"^7 6 6"],
    "33_e5_barrido_umbrales": [r"^ +(40|80) +20 +5 "],
    "50_mpls_ldp_vecinos_y_lfib": [r"^GigabitEthernet[12]/0 +Yes", r"State: Oper", r"Peer LDP Ident"],
    "51_ospf_costos_y_traceroute_etiquetas": [r"^Gi[12]/0 ", r"\* 10\.0\.14\.2", r"MPLS: Label"],
    "52_shaping_tramo_estrecho": [r"service-policy output", r"shape \(average\) cir 2000000", r"total drops"],
    "53_tuneles_rsvp_te": [r"up/up", r"explicit path option 1 is active", r"Explicit Route: 10\.0\.12\.2",
                           r"^    Explicit Route: 10\.0\.14\.1", r"1500K$"],
    "54_traceroute_video_vs_resto": [r"^ 2  10\.0\.(14|12)\.", r"via Tunnel0"],
    "55_snmpv3_routers_y_exporter": [r"Privacy Protocol: AES128", r'STRING: "P1"', r"Authentication failure",
                                     r"^up snmp-nucleo"],
    "57_t1_video_sin_te": [r"^== T1 · video", r"^ 2  10\.0\.14\.2"],
    "58_t2_video_con_te": [r"^== T2 · video", r"^ 2  10\.0\.12\.2"],
    "59_s1_falla_enlace_tunel": [r"path-option 2", r"1\.1\.5\.3$", r"administratively down", r"segundos con pérdida",
                                 r"path option 1 is active"],
    "70_sw_sur_vlans_puertos_gestion": [r"^(10|99) +(SUR-DATOS|GESTION)", r"^Vlan99 ", r"^Success rate is 100"],
    "71_sw_sur_dai_acl_estatica": [r"^ permit ip host", r"^ +10 +Enabled +Active", r"^ Gi0/0 +Trusted"],
    "72_sw_sur_stp_raiz_bpduguard": [r"This bridge is the root", r"Bpdu guard is enabled", r"Root guard is enabled",
                                      r"^Timer interval"],
    "73_sw_sur_port_security_lldp": [r"^ +Gi0/[123] .*Restrict", r"SecureSticky", r"^ +(Tx|Rx): disabled",
                                     r"^Total entries displayed: 0"],
    "74_a0_a1_gestion_y_arp_spoofing": [r"HTTP 000", r"lladdr ca:04:56:ae:00:08", r"0242\.9fc8\.6c00",
                                        r"^ +10 +\d+ +20 +0 +20"],
    "75_a3_a4_lldp_y_mac_flooding": [r"^Total entries displayed: 0", r"^Dynamic Address Count +: 1",
                                     r"^Security Violation Count +: 3000"],
    "76_a2_bpdu_guard_y_trap": [r"err-disabled bpduguard", r"This bridge is the root", r"BLOCK_BPDUGUARD",
                                r"^Gi0/3 .*connected"],
    "77_sw_sur_snmpv3_prometheus": [r'STRING: "sw-Sur"', r"^up snmp-nucleo sw-Sur"],
    "28_gui_publicadas_en_vpn": [r"10\.99\.0\.8:(3000|8181)", r"^active$"],
}

# recorte previo de capturas del navegador (x0, y0, x1, y1 en fracciones)
RECORTES = {
    "16_onos_gui_login_tunel_ssh.png": (0.34, 0.02, 0.66, 0.62),
}

# capturas del navegador: (x, y, ancho, alto) en fracciones de la imagen YA recortada
CAJAS = {
    "16_onos_gui_login_tunel_ssh.png": [(0.13, 0.63, 0.74, 0.2)],
    "17_onos_gui_topologia_vacia.png": [(0.75, 0.08, 0.235, 0.33)],
    "43_onos_gui_topologia_capa1.png": [(0.775, 0.075, 0.21, 0.29)],
    "44_grafana_tablero_capstone.png": [],
    "45_grafana_fila_detector.png": [(0.005, 0.35, 0.49, 0.32), (0.005, 0.67, 0.49, 0.315)],
    "19_onos_gui_1_device_ovs_prueba.png": [(0.75, 0.08, 0.235, 0.33), (0.553, 0.365, 0.047, 0.07)],
}


def main():
    os.makedirs(DOC, exist_ok=True)
    n = 0
    for f in sorted(os.listdir(RAW)):
        base, ext = os.path.splitext(f)
        if ext == ".txt":
            prompt, bloques = term.leer_txt(os.path.join(RAW, f))
            term.render(bloques, prompt, os.path.join(DOC, base + ".png"),
                        marcar=MARCAS.get(base, ()))
            n += 1
        elif ext == ".png" and not os.path.exists(os.path.join(RAW, base + ".txt")):
            dst = os.path.join(DOC, f)
            im = Image.open(os.path.join(RAW, f)).convert("RGB")
            if f in RECORTES:
                x0, y0, x1, y1 = RECORTES[f]
                W, H = im.size
                im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
            d = ImageDraw.Draw(im)
            W, H = im.size
            for x, y, w, h in CAJAS.get(f, []):
                d.rounded_rectangle([x * W, y * H, (x + w) * W, (y + h) * H],
                                    radius=10, outline=(220, 30, 30), width=4)
            d.rectangle([0, 0, W - 1, H - 1], outline=(160, 160, 160), width=2)  # borde
            im.save(dst)
            n += 1
    print(f"{n} capturas -> {DOC}")


if __name__ == "__main__":
    main()
