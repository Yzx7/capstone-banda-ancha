# capstone-host: imagen única para todos los hosts del Capstone (usuarios, atacantes,
# servidores web y de video). Ubuntu 20.04 + Apache 2.4, igual que el banco del paper [5].
# El rol se elige con la variable de entorno ROL (ver entrypoint.sh).
#
#   docker build -t capstone-host:1.1 .
FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive TZ=America/Lima LANG=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends \
        apache2 slowhttptest curl iperf3 \
        python3 python3-scapy python3-requests python3-prometheus-client \
        dsniff iproute2 iputils-ping tcpdump net-tools traceroute \
        dnsutils procps nano less ca-certificates tzdata \
    && a2enmod status \
    && rm -rf /var/lib/apt/lists/*

# mod_status visible desde cualquier IP (lo lee apache_exporter del NMS)
RUN printf '<Location "/server-status">\n    SetHandler server-status\n    Require all granted\n</Location>\nExtendedStatus On\n' \
        > /etc/apache2/conf-available/capstone-status.conf \
    && a2enconf capstone-status

COPY entrypoint.sh ataque ataque-l2 /usr/local/bin/
COPY roles/ /opt/capstone/roles/
RUN sed -i 's/\r$//' /usr/local/bin/entrypoint.sh /usr/local/bin/ataque /usr/local/bin/ataque-l2 /opt/capstone/roles/* \
    && chmod +x /usr/local/bin/entrypoint.sh /usr/local/bin/ataque /usr/local/bin/ataque-l2 /opt/capstone/roles/*

CMD ["/usr/local/bin/entrypoint.sh"]
