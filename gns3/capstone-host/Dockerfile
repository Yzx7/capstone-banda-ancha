# capstone-host: imagen única para todos los hosts del Capstone (usuarios, atacantes,
# servidores web y de video). Ubuntu 20.04 + Apache 2.4, igual que el banco del paper [5].
# El rol se elige con la variable de entorno ROL (ver entrypoint.sh). Con ROL=web, web.sh
# genera la portada (roles/web_portada.py: SSI + monitor en vivo en JS) y /ping.txt.
# Todos los hosts traen Chawan (`cha URL`) para ver las páginas desde la consola.
#
#   docker build -t capstone-host:1.1 .
FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive TZ=America/Lima LANG=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends \
        apache2 slowhttptest curl iperf3 \
        python3 python3-scapy python3-requests python3-prometheus-client \
        dsniff iproute2 iputils-ping tcpdump net-tools traceroute \
        dnsutils procps nano less ca-certificates tzdata xz-utils \
    && a2enmod status \
    && rm -rf /var/lib/apt/lists/*

# Chawan: navegador web de terminal (HTML + CSS + JS) para ver la portada, el monitor en
# vivo y /server-status desde la consola de GNS3. Binario oficial (corre con la glibc 2.31
# de 20.04), versión fija y verificada. Configuración en /etc/chawan (ver chawan.toml).
ARG CHAWAN_VERSION=0.5.4
ARG CHAWAN_SHA256=10bf24e1509e82bfaab98c610e7dae3b389eac7c40b2ab84dfc501068bb0c0b6
RUN V=$(echo "$CHAWAN_VERSION" | tr . -) \
    && curl -fsSL -o /tmp/chawan.tar.xz \
        "https://git.sr.ht/~bptato/chawan/refs/download/v${CHAWAN_VERSION}/chawan-${V}-linux-amd64.tar.xz" \
    && echo "${CHAWAN_SHA256}  /tmp/chawan.tar.xz" | sha256sum -c - \
    && tar xJf /tmp/chawan.tar.xz -C /tmp \
    && cp -r /tmp/chawan-${V}-linux-amd64/target/release/bin \
             /tmp/chawan-${V}-linux-amd64/target/release/libexec /usr/local/ \
    && rm -rf /tmp/chawan* \
    && cha --version
COPY chawan.toml /etc/chawan/config.toml
ENV CHA_DIR=/etc/chawan

# mod_status visible desde cualquier IP (lo lee apache_exporter del NMS)
RUN printf '<Location "/server-status">\n    SetHandler server-status\n    Require all granted\n</Location>\nExtendedStatus On\n' \
        > /etc/apache2/conf-available/capstone-status.conf \
    && a2enconf capstone-status

COPY entrypoint.sh ataque ataque-l2 /usr/local/bin/
COPY roles/ /opt/capstone/roles/
RUN sed -i 's/\r$//' /usr/local/bin/entrypoint.sh /etc/chawan/config.toml /usr/local/bin/ataque /usr/local/bin/ataque-l2 /opt/capstone/roles/* \
    && chmod +x /usr/local/bin/entrypoint.sh /usr/local/bin/ataque /usr/local/bin/ataque-l2 /opt/capstone/roles/*

CMD ["/usr/local/bin/entrypoint.sh"]
