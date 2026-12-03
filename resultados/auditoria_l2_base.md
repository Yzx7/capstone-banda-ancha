# Auditoría L2 de la zona Sur — base (2026-12-02 23:16)

| # | Ataque | Control | Evidencia | Resultado |
|---|---|---|---|---|
| V0 | — (verificación) | conectividad del abonado | usu-S1 → web-1 cruzando el núcleo: HTTP 200 | **OK** |
| A0 | Salto al plano de gestión (IP 132.1.2.250 en atk-L2 → API de ONOS) | VLAN 10 (datos) separada de la VLAN 99 (gestión) | API REST de ONOS desde atk-L2: HTTP 200 | **VULNERABLE** |
| A1 | ARP spoofing / MiTM (Scapy, 32 respuestas falsas) | Dynamic ARP Inspection + ACL ARP estática | usu-S1 ve al GW en 0242.5e3c.9f00 (real ca04.56ae.0008); PE-Sur ve a usu-S1 en 0242.5e3c.9f00; descartes DAI 0→0 | **VULNERABLE** |
| A3 | Inyección LLDP (vecino falso «CORE-FALSO») | LLDP solo en el uplink (no lldp transmit/receive en acceso) | show lldp neighbors muestra CORE-FALSO en Gi0/3 | **VULNERABLE** |
| A4 | MAC flooding (3000 MAC de origen aleatorias) | port-security (máx. 1 MAC sticky, violación restrict) | MAC dinámicas en la tabla 14→3014; violaciones de port-security 0→0 | **VULNERABLE** |
| A2 | BPDU de prioridad 0 (root falso, script de la Tarea 03) | BPDU Guard + PortFast en acceso; Root Guard en el uplink | el atacante quedó como raíz de STP; Gi0/3 sigue arriba | **VULNERABLE** |
