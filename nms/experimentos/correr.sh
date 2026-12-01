#!/bin/bash
# Orquesta un experimento desde la GNS3 VM (usa los atajos `nms` y `en`).
#   correr.sh E1 observar 0         # línea base: 3 min sin ataque
#   correr.sh E2 observar 240       # ataque de 240 s, detector solo observa
#   correr.sh E4 bloquear 240       # ataque de 240 s, detector bloquea
# Fases: 60 s antes · ataque · 150 s después (recuperación). Log: /tmp/<EXP>.log
EXP=$1; MODO=$2; DUR=${3:-0}; CON=${CON:-400}
X="python3 /home/ubuntu/nms/experimentos/experimento.py"
set -x
# estado limpio: sin reglas ACL, detector reiniciado en el modo pedido
nms "curl -s -u onos:rocks -X DELETE http://132.1.2.1:8181/onos/v1/acl/rules"
nms "sudo sed -i 's/^MODO=.*/MODO=$MODO/' /etc/default/detector && sudo systemctl restart detector"
en atk-N pkill slowhttptest
sleep 40                                   # que el detector tenga historial
# conexiones TCP establecidas en web-1:80 cada 5 s, medidas con ss dentro del
# contenedor (mod_status deja de responder cuando no quedan workers libres)
( while :; do echo "$(date +%s),$(en web-1 sh -c 'ss -Htn state established "( sport = :80 )" | wc -l')"
  sleep 5; done ) > /tmp/${EXP}_ss.csv 2>/dev/null &
SS=$!
nms "$X marca $EXP inicio"
if [ "$DUR" -gt 0 ]; then
  sleep 60
  nms "$X marca $EXP ataque_ini"
  en atk-N sh -c "mkdir -p /root/ataques; DURACION=$DUR setsid ataque 172.20.100.10 $CON > /root/ataques/$EXP.log 2>&1 &"
  sleep "$DUR"
  en atk-N pkill slowhttptest
  nms "$X marca $EXP ataque_fin"
  sleep 150
else
  sleep 180
fi
nms "$X marca $EXP fin"
kill $SS
nms "$X resumen $EXP"
echo "conexiones TCP en web-1:80 -> /tmp/${EXP}_ss.csv"
