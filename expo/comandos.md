# Comandos

| Etiqueta | Dónde se escribe |
|---|---|
| **VM-1 → X** | terminal `ssh gns3-capstone` n.º 1; el comando corre dentro del nodo **X** |
| **VM-2 → X** | terminal `ssh gns3-capstone` n.º 2 (queda abierta mostrando el log) |
| **GNS3 → consola de X** | GUI de GNS3, doble clic en el nodo **X** |
| **Wireshark · A ↔ B** | ventana de Wireshark de la captura del enlace **A ↔ B** (barra de filtro) |

---

## T2

**VM-1 → acc-N**
```
en acc-N ovs-vsctl show | grep -A3 "Bridge br0"
```
**VM-1 → acc-N**
```
en acc-N ovs-ofctl -O OpenFlow13 dump-flows br0 | sed 's/cookie=[^,]*, //; s/send_flow_rem //' | cut -c1-150
```
**VM-1 → NMS** (consulta la API de ONOS)
```
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/devices | jq -r '.devices[] | [.id, .available, .annotations.managementAddress] | @tsv'"
```
**VM-1 → NMS** (consulta la API de ONOS)
```
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/applications | jq -r '.applications[] | select(.state==\"ACTIVE\") | .name'" | grep -E "fwd|acl|openflow$"
```
**VM-1 → NMS** (consulta la API de ONOS)
```
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/hosts | jq -r '.hosts[] | [.ipAddresses[0], .locations[0].elementId, .locations[0].port] | @tsv'"
```

## T3

**VM-1 → web-1**
```
en web-1 grep -E "^Timeout|^KeepAlive " /etc/apache2/apache2.conf
```
**VM-1 → web-1**
```
en web-1 grep MaxRequestWorkers /etc/apache2/mods-enabled/mpm_event.conf
```
**VM-1 → web-1**
```
en web-1 sh -c 'curl -s "http://localhost/server-status?auto" | grep -E "^(BusyWorkers|IdleWorkers)"'
```
**VM-1 → usu-N1**
```
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```

## T4

**VM-1 → atk-N**
```
en atk-N grep slowhttptest /usr/local/bin/ataque
```
**VM-1 → NMS**
```
nms "grep -v '^#' /etc/default/detector"
```
**VM-1 → NMS**
```
nms "sed -n 70,74p /opt/detector/detector.py"
```
**VM-1 → NMS**
```
nms "sed -n 123,125p /opt/detector/detector.py"
```

## T5

**GNS3 → clic derecho en el enlace acc-N ↔ atk-N → Start capture** (abre Wireshark · acc-N ↔ atk-N)

**GNS3 → clic derecho en el enlace acc-N ↔ S-MGMT → Start capture** (abre Wireshark · acc-N ↔ S-MGMT)

**VM-2 → NMS** (se deja corriendo)
```
nms "sudo tail -n 0 -f /var/log/detector/eventos.jsonl"
```
**GNS3 → consola de atk-N** (se deja corriendo)
```
ataque
```

## T6

**Wireshark · acc-N ↔ atk-N**
```
ip.src==172.20.1.66 && tcp.len>0 && tcp.len<100
```
**VM-1 → usu-N1**
```
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
**VM-1 → web-1**
```
en web-1 sh -c 'curl -s "http://localhost/server-status?auto" | grep -E "^(BusyWorkers|IdleWorkers|ConnsTotal)"'
```
**Wireshark · acc-N ↔ S-MGMT**
```
openflow_v4.type == 10 || openflow_v4.type == 14
```

## T7

**VM-1 → NMS** (consulta la API de ONOS)
```
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/acl/rules"
```
**VM-1 → acc-N**
```
en acc-N ovs-ofctl -O OpenFlow13 dump-flows br0 | grep drop
```
**Wireshark · acc-N ↔ S-MGMT**
```
openflow_v4.flowmod.priority == 30000
```
**Wireshark · acc-N ↔ S-MGMT**
```
openflow_v4.type == 18 || openflow_v4.type == 19
```

## T8

**Wireshark · acc-N ↔ atk-N**
```
tcp.flags.syn==1 && ip.addr==172.20.1.66
```
**VM-1 → atk-N**
```
en atk-N sh -c 'sed "s/\x1b\[[0-9;]*m//g" /root/ataques/ultimo.out' | grep -E "status on|^connected|service available" | tail -3
```
**VM-1 → usu-N1**
```
en usu-N1 curl -s -m 10 -o /dev/null -w "HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
**VM-1 → web-1**
```
en web-1 sh -c 'curl -s "http://localhost/server-status?auto" | grep -E "^(BusyWorkers|IdleWorkers)"'
```

## T9

**GNS3 → consola de atk-N:** `Ctrl+C`

**VM-1 → atk-N**
```
en atk-N pkill slowhttptest
```
**VM-1 → NMS** (borra las reglas en ONOS)
```
nms "curl -s -u onos:rocks -X DELETE http://132.1.2.1:8181/onos/v1/acl/rules -w 'DELETE %{http_code}\n'"
```
**VM-1 → NMS** (consulta la API de ONOS)
```
nms "curl -s -u onos:rocks http://132.1.2.1:8181/onos/v1/acl/rules"
```

**GNS3 → clic derecho en los enlaces acc-N ↔ atk-N y acc-N ↔ S-MGMT → Stop capture**

---

## T10

**GNS3 → clic derecho en el enlace PE-Norte ↔ P1 → Start capture**

**GNS3 → consola de PE-Norte**
```
enable
terminal length 0
show mpls traffic-eng tunnels brief | include VIDEO
show ip route 172.20.100.20
show mpls traffic-eng tunnels Tunnel0 | include State:|Explicit Route|OutLabel
show ip rsvp reservation
```
**GNS3 → consola de P1**
```
enable
terminal length 0
show mpls forwarding-table
```
**VM-1 → srv-video**
```
en srv-video tail -3 /var/log/iperf3.log
```
**Wireshark · PE-Norte ↔ P1**
```
mpls
```
**Wireshark · PE-Norte ↔ P1**
```
rsvp
```

### S1

**GNS3 → consola de PE-Norte**
```
configure terminal
interface GigabitEthernet1/0
shutdown
end
show mpls traffic-eng tunnels Tunnel0 | include State:|Explicit Route|OutLabel
```
**VM-1 → srv-video**
```
en srv-video sh -c 'grep -E "\(([1-9][0-9]*(\.[0-9]+)?)%\)" /var/log/iperf3.log | tail -2'
```
**VM-1 → NMS**
```
nms "sudo tr -d '\000' < /var/log/snmptraps.log" | grep -a -A3 "1\.1\.5\.3$" | tail -4
```
**GNS3 → consola de PE-Norte** (esperar ~30 s; repetir el reoptimize si sigue `dynamic`)
```
configure terminal
interface GigabitEthernet1/0
no shutdown
end
mpls traffic-eng reoptimize Tunnel0
show mpls traffic-eng tunnels Tunnel0 | include State:
```
**GNS3 → consola de PE-DC**
```
enable
mpls traffic-eng reoptimize Tunnel1
show mpls traffic-eng tunnels Tunnel1 | include State:
```

**GNS3 → clic derecho en el enlace PE-Norte ↔ P1 → Stop capture**

---

## T11

**GNS3 → clic derecho en el enlace sw-Sur ↔ atk-L2 → Start capture**

### A1

**VM-1 → atk-L2**
```
en atk-L2 ataque-l2 arp --segundos 12
```
**VM-1 → usu-S1**
```
en usu-S1 sh -c 'ping -c1 -W1 172.20.2.1 >/dev/null; ip neigh show 172.20.2.1'
```
**GNS3 → consola de sw-Sur**
```
enable
terminal length 0
show ip arp inspection statistics vlan 10
show logging | include SW_DAI
```
**Wireshark · sw-Sur ↔ atk-L2**
```
arp.opcode==2 && eth.src==02:42:5e:3c:9f:00
```

### A4

**VM-1 → atk-L2**
```
en atk-L2 ataque-l2 macflood --tramas 1000
```
**GNS3 → consola de sw-Sur**
```
show port-security interface Gi0/3
show logging | include PORT_SECURITY
show interfaces status | include Gi0/3
```
**Wireshark · sw-Sur ↔ atk-L2**
```
arp.src.proto_ipv4==172.20.2.200
```

### A0

**VM-1 → atk-L2**
```
en atk-L2 sh -c 'ip addr add 132.1.2.250/24 dev eth0; curl -s -m 6 -o /dev/null -w "API ONOS: HTTP %{http_code}\n" -u onos:rocks http://132.1.2.1:8181/onos/v1/devices; ping -c2 -W1 132.1.2.1 | tail -2; ip addr del 132.1.2.250/24 dev eth0'
```
**Wireshark · sw-Sur ↔ atk-L2**
```
arp.dst.proto_ipv4==132.1.2.1
```
**VM-1 → NMS**
```
nms "sudo tr -d '\000' < /var/log/snmptraps.log" | grep -a -E "41\.1\.2\.3\.1\.5\." | cut -c1-140 | tail -3
```
**VM-1 → usu-S1**
```
en usu-S1 curl -s -m 10 -o /dev/null -w "usu-S1 HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```
**VM-1 → lento-S**
```
en lento-S curl -s -m 20 -o /dev/null -w "lento-S HTTP %{http_code} en %{time_total} s\n" http://172.20.100.10/
```

**GNS3 → clic derecho en el enlace sw-Sur ↔ atk-L2 → Stop capture**
