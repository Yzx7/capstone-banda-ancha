#!/bin/bash
# ROL=usuario: navegación periódica + métricas en :9200
exec python3 /opt/capstone/roles/usuario.py >> /var/log/capstone-usuario.log 2>&1
