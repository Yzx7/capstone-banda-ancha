#!/bin/bash
# ROL=lento: usuario LEGÍTIMO con un enlace malo (300 ms, 256 kbit/s). Además de navegar,
# descarga un archivo grande con 6 conexiones en paralelo, como un navegador. Esas
# conexiones duran minutos y llevan pocos bytes/s cada una: parecen "low-and-slow",
# pero son pocas. Es el caso con el que se prueba que el detector NO da falsos
# positivos (E5).
tc qdisc replace dev eth0 root netem delay 300ms rate 256kbit
(
  while true; do
    for i in 1 2 3 4 5 6; do
      curl -s -o /dev/null --max-time 600 "http://${WEB:-172.20.100.10}/grande.bin" &
    done
    wait
    sleep 5
  done
) &
exec /opt/capstone/roles/usuario.sh
