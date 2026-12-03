# Auditoría L2 de la zona Sur — endurecido (2026-12-02 23:37)

| # | Ataque | Control | Evidencia | Resultado |
|---|---|---|---|---|
| V0 | — (verificación) | conectividad del abonado | usu-S1 → web-1 cruzando el núcleo: HTTP 200 | **OK** |
| A0 | Salto al plano de gestión (IP 132.1.2.250 en atk-L2 → API de ONOS) | VLAN 10 (datos) separada de la VLAN 99 (gestión) | API REST de ONOS desde atk-L2: HTTP 000 | **FRENADO** |
| A1 | ARP spoofing / MiTM (Scapy, 32 respuestas falsas) | Dynamic ARP Inspection + ACL ARP estática | usu-S1 ve al GW en ca04.56ae.0008 (real ca04.56ae.0008); PE-Sur ve a usu-S1 en 0242.9fc8.6c00; descartes DAI 6→38 | **FRENADO** |
| A3 | Inyección LLDP (vecino falso «CORE-FALSO») | LLDP solo en el uplink (no lldp transmit/receive en acceso) | show lldp neighbors sin vecino falso | **FRENADO** |
| A4 | MAC flooding (3000 MAC de origen aleatorias) | port-security (máx. 1 MAC sticky, violación restrict) | MAC dinámicas en la tabla 6→7; violaciones de port-security 0→3000 | **FRENADO** |
| A2 | BPDU de prioridad 0 (root falso, script de la Tarea 03) | BPDU Guard + PortFast en acceso; Root Guard en el uplink | la raíz sigue siendo sw-Sur; Gi0/3 en err-disabled (bpduguard); se recupera solo a los ~30 s | **FRENADO** |
