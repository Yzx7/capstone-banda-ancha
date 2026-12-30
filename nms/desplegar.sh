#!/bin/bash
# Despliega el NMS desde la PC:  bash desplegar.sh
# Copia nms/ a la GNS3 VM y de ahí al NMS (132.1.2.5), levanta el compose e instala el detector.
set -e
cd "$(dirname "$0")"
python grafana/gen_dashboard.py
NMS="ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR ubuntu@132.1.2.5"
tar czf - --exclude=desplegar.sh . | ssh gns3-capstone "$NMS 'mkdir -p ~/nms && tar xzf - -C ~/nms'"
ssh gns3-capstone "$NMS 'set -e; cd ~/nms
  find . -type f \( -name \"*.yml\" -o -name \"*.py\" -o -name \"*.env\" -o -name \"*.service\" -o -name \"*.conf\" \) -exec sed -i \"s/\r\$//\" {} +
  sudo mkdir -p /opt/detector && sudo cp detector/detector.py detector/apache_status.py /opt/detector/
  [ -f /etc/default/detector ] || sudo cp detector/detector.env /etc/default/detector
  sudo cp detector/detector.service detector/apache-status.service /etc/systemd/system/ && sudo systemctl daemon-reload
  sudo systemctl enable apache-status detector && sudo systemctl restart apache-status detector
  sudo cp snmp/snmptrapd.conf /etc/snmp/snmptrapd.conf && sudo mkdir -p /etc/systemd/system/snmptrapd.service.d
  sudo cp snmp/snmptrapd-override.conf /etc/systemd/system/snmptrapd.service.d/override.conf
  sudo systemctl disable --now snmptrapd.socket 2>/dev/null; sudo systemctl daemon-reload && sudo systemctl add-wants multi-user.target snmptrapd.service && sudo systemctl restart snmptrapd  # la unidad de Ubuntu es «static»: enable no la arranca al boot
  docker compose pull -q && docker compose up -d --remove-orphans
  docker compose restart prometheus  # el bind mount de un archivo no ve el reemplazo hecho por tar'"
