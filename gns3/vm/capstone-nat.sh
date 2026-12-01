#!/bin/sh
# NAT del plano de gestion del Capstone (132.1.2.0/24 -> eth0)
R=132.1.2.0/24
iptables -t nat -C POSTROUTING -s $R -o eth0 -j MASQUERADE 2>/dev/null || iptables -t nat -A POSTROUTING -s $R -o eth0 -j MASQUERADE
for d in -i -o; do iptables -C DOCKER-USER $d br-mgmt -j ACCEPT 2>/dev/null || iptables -I DOCKER-USER $d br-mgmt -j ACCEPT; done
