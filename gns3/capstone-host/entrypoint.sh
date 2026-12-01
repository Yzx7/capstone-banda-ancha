#!/bin/bash
# Arranque de capstone-host. GNS3 ya configuró la IP (/etc/network/interfaces) antes
# de ejecutar este CMD. Según $ROL lanza el servicio del host y deja una shell en la
# consola de GNS3.
ROL="${ROL:-usuario}"
echo "capstone-host | ROL=$ROL | $(hostname)"

if [ -x "/opt/capstone/roles/$ROL.sh" ]; then
    "/opt/capstone/roles/$ROL.sh" &
fi

exec /bin/bash
