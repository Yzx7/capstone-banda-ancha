#!/bin/bash
# ROL=video-cli: "streaming" UDP constante de 1 Mbit/s hacia srv-video. Se reconecta solo.
while true; do
  iperf3 -c "${VIDEO:-172.20.100.20}" -u -b 1M -t 3600 -i 10 --logfile /var/log/iperf3-cli.log
  sleep 3
done
