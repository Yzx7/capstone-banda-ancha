#!/bin/bash
# ROL=web: Apache 2.4 (mpm_event) con MaxRequestWorkers 150, como en el paper [5].
# Caso base SIN defensa en el servidor: mod_reqtimeout apagado (Ubuntu lo trae activo
# y atenúa Slowloris). Para el experimento con defensa en el servidor: REQTIMEOUT=on.
if [ "${REQTIMEOUT:-off}" = "off" ]; then a2dismod -q -f reqtimeout; else a2enmod -q reqtimeout; fi
sed -i 's/^\(\s*MaxRequestWorkers\s*\).*/\1150/' /etc/apache2/mods-available/mpm_event.conf
# Timeout 60 s (Ubuntu trae 300): sigue muy por encima de los 10 s entre cabeceras de
# Slowloris, así que el ataque funciona igual, pero tras el bloqueo los workers
# atascados se liberan en <= 60 s en vez de 5 min.
sed -i "s/^Timeout .*/Timeout ${TIMEOUT:-60}/" /etc/apache2/apache2.conf
echo "<h1>$(hostname)</h1><p>Capstone Banda Ancha - servidor web</p>" > /var/www/html/index.html
# archivo de 5 MB para las descargas largas del usuario "lento"
[ -f /var/www/html/grande.bin ] || head -c 5M /dev/urandom > /var/www/html/grande.bin
apache2ctl start
