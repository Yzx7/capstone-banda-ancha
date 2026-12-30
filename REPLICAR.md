# Reconstruir el laboratorio desde cero

La VM original se eliminó el 2026-12-24. Antes de borrarla se siguió esta misma guía sobre la
GNS3 VM vaciada (sin imágenes Docker, NMS, plantillas ni proyecto) y el laboratorio volvió
completo: ver «Prueba de réplica». Tiempo de máquina: unos 15 minutos.

## 1. Qué hace falta

| Pieza | Detalle |
|---|---|
| Servidor | GNS3 VM **2.2.58.1** (KVM o la de VMware/VirtualBox) con virtualización anidada, 8 vCPU, **18 GB** de RAM (usa ~10) e Internet. Disco: 20 GB de sistema + unos 30 GB en `/opt` |
| PC | GNS3 GUI 2.2.58, Python 3 con `requests` y `Pillow`, Git Bash, `ssh` |
| Imágenes Cisco (con licencia, no incluidas) | `c7200-adventerprisek9-mz.124-24.T5.image` · `vios_l2-adventerprisek9-m.03.2017.qcow2`. El instalador comprueba su SHA-256 |

**Crear la VM en Proxmox** (así era la original): importar los dos qcow2 de `GNS3.VM.KVM.2.2.58.1.zip`
(releases de `GNS3/gns3-gui` en GitHub) con `qm importdisk` y estos parámetros:

```
machine q35 · cpu host · cores 8 · memory 18432 · balloon 0 · cpuunits 50 · onboot 0
scsihw virtio-scsi-single · virtio0 = disco de sistema · virtio1 = disco de /opt · net0 virtio
```

Si la red no tiene DHCP, escribir la IP fija en `/etc/netplan/90_gns3vm_static_netcfg.yaml`
(dentro del qcow2 con `qemu-nbd` antes de importarlo, o por la consola de la VM).

## 2. Acceso desde la PC

`~/.ssh/config` necesita el alias **`gns3-capstone`** (lo usan todos los scripts), con llave:

```
Host gns3-capstone
    HostName <IP de la GNS3 VM>
    User gns3
```

URL de la API, en `privado/entorno.json` (fuera del repo) o en la variable `GNS3_API`:
`{"GNS3_API": "http://<IP>:80/v2"}`. Si el servidor tiene `auth = True`:
`http://usuario:clave@<IP>:80/v2`.

## 3. Pasos

```bash
# 3.1 imágenes Cisco
ssh gns3-capstone 'mkdir -p /opt/gns3/images/IOS /opt/gns3/images/QEMU'
scp c7200-adventerprisek9-mz.124-24.T5.image gns3-capstone:/opt/gns3/images/IOS/
scp vios_l2-adventerprisek9-m.03.2017.qcow2  gns3-capstone:/opt/gns3/images/QEMU/

# 3.2 base de la VM: br-mgmt + NAT, atajos, imágenes Docker, NMS y plantillas (~2 min)
tar czf - gns3 nms/experimentos tools | ssh gns3-capstone 'mkdir -p ~/capstone && tar xzf - -C ~/capstone'
ssh gns3-capstone "LLAVE_PC='$(cat ~/.ssh/id_ed25519.pub)' bash ~/capstone/gns3/vm/instalar_vm.sh"
#   con autenticación en GNS3, anteponer  GNS3_USER=... GNS3_PASS=...  a LLAVE_PC

# 3.3 topología (en Windows: export PYTHONIOENCODING=utf-8)
python gns3/build_project.py crear      # ¡borra el proyecto Capstone-Hibrida si existe!
python gns3/build_project.py arrancar   # enciende los 22 nodos y configura ONOS
python gns3/build_project.py capa3      # ~2 min después: sw-Sur endurecido
python gns3/iconos.py                   # opcional: íconos propios

# 3.4 NMS: esperar a que cloud-init termine y desplegar
ssh gns3-capstone 'nms cloud-init status --wait'
bash nms/desplegar.sh
```

`crear` ya incluye la Capa 2 (MPLS, RSVP-TE, SNMPv3). `capa3` va aparte porque la ACL de DAI
lleva las MAC de los nodos, que cambian en cada creación.

**Interfaces web.** Por túnel:
`ssh -N -L 8181:132.1.2.1:8181 -L 3000:132.1.2.5:3000 -L 9090:132.1.2.5:9090 gns3-capstone`
→ ONOS `localhost:8181/onos/ui` (onos/rocks), Grafana `localhost:3000` (admin/capstone).
Para dejarlas fijas en la IP de una VPN: `gns3/vm/capstone-gui@.service` y su `.env.txt`.

## 4. Verificación

| Qué | Cómo (en la GNS3 VM) | Esperado |
|---|---|---|
| SDN | `en acc-N ovs-vsctl show` (y dc-1, dc-2) | `is_connected: true` |
| Servicio | `en usu-N1 curl -s -o /dev/null -w '%{http_code}' http://172.20.100.10/` | 200 |
| Núcleo | consola de PE-Norte: `show ip ospf neighbor`, `show mpls ldp neighbor`, `show mpls traffic-eng tunnels brief` | FULL · Oper · túneles up/up |
| Monitoreo | Prometheus → *Targets* | 14/14 `up` |
| Detector | `nms systemctl is-active detector` | active |
| Zona Sur | `en usu-S1 ping -c 30 -i 0.3 -q 172.20.2.66` | 0 % de pérdida |
| Defensa | `en atk-N ataque`; `nms sudo tail -f /var/log/detector/eventos.jsonl` | bloqueo de 172.20.1.66 en ~30 s |
| Auditoría L2 | en la PC: `python gns3/auditoria_l2.py endurecido` | A0–A4 frenados |

Tras un bloqueo, limpiar las reglas:
`nms "curl -s -u onos:rocks -X DELETE http://132.1.2.1:8181/onos/v1/acl/rules"`.

Experimentos: `correr.sh E1 observar 0`, `correr.sh E2 observar 240`, `correr.sh E4 bloquear 240`,
`te.sh T1|T2`, `s1.sh`. E5: `nms/experimentos/replay.py` sobre `flujos.jsonl`. La demo comentada
está en [`expo/demo_tecnica.md`](expo/demo_tecnica.md).

## 5. Fallos conocidos

- **sw-Sur pierde 10–30 % de los paquetes tras su primer arranque.** Stop/Start de ese nodo y
  esperar ~2 min → 0 %. Volvió a pasar en la réplica: contar con ello.
- **Un nodo Docker en verde pero sin interfaces:** Stop/Start del nodo.
- **ONOS pierde `fwd` al reabrir el proyecto** (no tiene volumen): `arrancar` ya lo reaplica;
  a mano, `build_project.py sdn`.
- **E4b y la demo usan `Timeout 20` en web-1**; la imagen trae 60. El cambio en caliente está en
  `expo/guion.md` y se pierde al recrear el nodo.
- **`te.sh` y `s1.sh` matan el rol de video de vid-N**: Stop/Start de vid-N al terminar.
- **`nms` dentro de un script pasado por `ssh ... bash -s`** se traga el resto del script por la
  entrada estándar: usar `nms ... </dev/null`.
- **`/var/log/detector/flujos.jsonl` crece ~70 MB por día** (`GRABAR` en `/etc/default/detector`).
- **`apagar` se detiene en el primer apagado de un laboratorio recién creado** («faltan 5,
  sobran 36»): compara el texto que escribió `crear` con el formato de IOS. Es un falso positivo;
  apagar el NMS (`nms sudo poweroff`) y detener los nodos desde GNS3.
- Imágenes flotantes: las de Docker están fijadas por *digest*; la cloud de Ubuntu 22.04 es la
  `current` (la medida tenía SHA-256 `da36449a…b90281`).

## 6. Apagar y eliminar

```bash
python gns3/build_project.py apagar     # comprueba startup = running, apaga el NMS y cierra
# en el hipervisor:  qm shutdown <vmid>   ·   para borrarla:  qm destroy <vmid> --purge
```

## Prueba de réplica (2026-12-24)

Sobre la misma GNS3 VM, vaciada antes. Instalador 2 min · `crear` 1 min 48 s · `arrancar` 1 min 5 s.

| Comprobación | Resultado |
|---|---|
| SDN, núcleo y túneles | 3 OVS conectados · OSPF FULL y LDP Oper (en PE-Norte) · Tunnel0/1 up |
| Prometheus | 14/14 targets `up` |
| Ataque desde atk-N | bloqueado a los ~34 s; HTTP 200 después |
| Auditoría L2 | A0–A4 frenados |
| sw-Sur | 23 % de pérdida al primer arranque → 0 % tras Stop/Start |

Corregido gracias a la prueba: `desplegar.sh` no activaba el servicio `detector`; la llave SSH del
NMS era la de la VM original (ahora se inyecta la de la VM nueva); faltaban `tools/nms` y el
netplan de `br-mgmt`; `crear_plantillas.py` no admitía autenticación.

**No se probó:** crear la VM desde el zip de GNS3 (§1), repetir E1–E5, T1/T2 y S1, ni
las interfaces por VPN.
