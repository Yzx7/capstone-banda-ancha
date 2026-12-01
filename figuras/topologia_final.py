"""Topología final del Capstone (red híbrida: núcleo MPLS/RSVP-TE + bordes SDN + zona L2 legada).
Uso (cwd = proyecto_capstone/figuras):  python topologia_final.py  -> topologia_final.png
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse
from matplotlib.lines import Line2D

SDN = '#1f4e9c'; MPLS = '#c2560c'; L2 = '#6b4fa0'; MGMT = '#1f6f3f'; ATK = '#b3261e'; NEG = '#222222'

fig, ax = plt.subplots(figsize=(13, 8.4), dpi=170)
ax.set_xlim(0, 130); ax.set_ylim(-5, 85); ax.axis('off')


def caja(x, y, w, h, t, s='', c=NEG, f='#ffffff', fs=8.6):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.3,rounding_size=1',
                                fc=f, ec=c, lw=1.5, zorder=3))
    ax.text(x, y + (1.1 if s else 0), t, ha='center', va='center', fontsize=fs, weight='bold', zorder=4)
    if s:
        ax.text(x, y - 1.4, s, ha='center', va='center', fontsize=6.6, color='#333', zorder=4)


def l(p, q, c=NEG, ls='-', lw=1.3, z=1):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=c, ls=ls, lw=lw, zorder=z)


def zona(x, y, w, h, titulo, c, fill):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.5,rounding_size=2',
                                fc=fill, ec=c, lw=1.2, ls='--', zorder=0))
    ax.text(x + 1.2, y + h - 1.6, titulo, fontsize=8.4, weight='bold', color=c, va='top')


# ---------------- plano de gestión (arriba) ----------------
zona(2, 70.5, 126, 12.5, 'PLANO DE GESTIÓN Y CONTROL (fuera de banda) · 132.1.2.0/24', MGMT, '#f1f8f3')
caja(22, 76, 22, 5.2, 'ONOS 2.7.0', '132.1.2.1 · fwd · ACL · REST', MGMT, '#e6f3ea')
caja(65, 76, 18, 5.2, 'S-MGMT', 'switch de gestión', MGMT, '#e6f3ea')
caja(106, 76, 34, 5.2, 'NMS', '132.1.2.5 · Prometheus · Grafana · detector.py', MGMT, '#e6f3ea')
l((33, 76), (56, 76), MGMT, lw=1.6); l((74, 76), (89, 76), MGMT, lw=1.6)
ax.text(65, 71.6, 'OpenFlow (ONOS ↔ OVS) y SNMPv3 (NMS ↔ routers) viajan por aquí, nunca por el plano de datos',
        ha='center', fontsize=6.8, color=MGMT, style='italic')

# ---------------- núcleo MPLS (centro, rombo) ----------------
zona(41, 18, 48, 50, 'NÚCLEO MPLS + RSVP-TE · OSPF área 0', MPLS, '#fdf3ec')
PN, P1, PDC, PS = (49, 43), (65, 59), (81, 43), (65, 27)
for a, b in ((PN, P1), (P1, PDC), (PDC, PS), (PS, PN)):
    l(a, b, MPLS, lw=2.6)
caja(*PN, 13, 5.2, 'PE-Norte', 'R1 · C7200', MPLS, '#fde6d6')
caja(*P1, 13, 5.2, 'P1', 'R2 · C7200', MPLS, '#fde6d6')
caja(*PDC, 13, 5.2, 'PE-DC', 'R3 · C7200', MPLS, '#fde6d6')
caja(*PS, 13, 5.2, 'PE-Sur', 'R4 · C7200', MPLS, '#fde6d6')
# túnel TE PE-Norte -> P1 -> PE-DC
ax.annotate('', xy=(76.5, 49), xytext=(53.5, 49), arrowprops=dict(arrowstyle='->', color=MPLS, lw=1.4, ls='--',
            connectionstyle='arc3,rad=-0.55'))
ax.text(65, 47.2, 'Túnel RSVP-TE\n(video, BW reservado)', ha='center', fontsize=6.8, color=MPLS, weight='bold')
ax.text(73.5, 31, 'enlace estrecho\n(2 Mbit/s)', fontsize=6.3, color=MPLS, ha='left')

# ---------------- Zona Norte SDN (izquierda arriba) ----------------
zona(2, 38, 34, 31, 'ZONA NORTE (SDN) · 172.20.1.0/24', SDN, '#eef2fb')
AN = (19, 46)
caja(*AN, 13, 5, 'acc-N', 'OVS · OF 1.3', SDN, '#dfe8f8')
hN = [((7, 62), 'usu-N1', '.11', SDN), ((15, 62), 'usu-N2', '.12', SDN),
      ((23, 62), 'vid-N', '.30', SDN), ((31, 62), 'atk-N', '.66', ATK)]
for (p, n, ip, c) in hN:
    l(AN, p, c if c == ATK else SDN, lw=1.8 if c == ATK else 1.2)
    caja(*p, 7.2, 4.6, n, ip, c, '#fdeeee' if c == ATK else '#ffffff', fs=7.4)
l(AN, PN, NEG, lw=1.6)

# ---------------- Zona Sur L2 legada (izquierda abajo) ----------------
zona(2, 2, 34, 31, 'ZONA SUR (L2 legada, auditada)\n172.20.2.0/24', L2, '#f4f0fa')
SS = (19, 22.5)
caja(*SS, 15, 5.6, 'sw-Sur', 'IOSvL2 · DAI · port-sec\nBPDU/Root Guard', L2, '#e9e2f5', fs=8)
hS = [((8, 9), 'usu-S1', '.11', L2), ((19, 9), 'lento-S', '.12 · netem', L2), ((30, 9), 'atk-L2', '.66', ATK)]
for (p, n, ip, c) in hS:
    l(SS, p, c if c == ATK else L2, lw=1.8 if c == ATK else 1.2)
    caja(*p, 9, 4.6, n, ip, c, '#fdeeee' if c == ATK else '#ffffff', fs=7.4)
l(SS, PS, NEG, lw=1.6)

# ---------------- Centro de datos SDN (derecha) ----------------
zona(94, 10, 34, 59, 'CENTRO DE DATOS (SDN)\n172.20.100.0/24', SDN, '#eef2fb')
D1, D2 = (111, 43), (111, 26)
caja(*D1, 13, 5, 'dc-1', 'OVS · OF 1.3', SDN, '#dfe8f8')
caja(*D2, 13, 5, 'dc-2', 'OVS · OF 1.3', SDN, '#dfe8f8')
l((109, 40.5), (109, 28.5), SDN, lw=1.8); l((113, 40.5), (113, 28.5), SDN, lw=1.8)
ax.text(114.5, 34.5, '2 enlaces', fontsize=6.3, color=SDN)
l(PDC, D1, NEG, lw=1.6)
for (p, n, ip) in (((101, 58), 'web-1', '.10 Apache'), ((111, 58), 'web-2', '.11 Apache'),
                   ((121, 58), 'NMS', 'eth1 .5')):
    l(D1, p, SDN); caja(*p, 9, 4.6, n, ip, SDN, '#ffffff', fs=7.4)
caja(111, 14.5, 11, 4.6, 'srv-video', '.20 iperf3', SDN, '#ffffff', fs=7.4)
l(D2, (111, 14.5), SDN)

# ---------------- leyenda ----------------
leg = [Line2D([0], [0], color=SDN, lw=2, label='Dominio SDN (ONOS + Open vSwitch)'),
       Line2D([0], [0], color=MPLS, lw=2.6, label='Núcleo MPLS/RSVP-TE (routers C7200)'),
       Line2D([0], [0], color=L2, lw=2, label='L2 legada endurecida (IOSvL2)'),
       Line2D([0], [0], color=ATK, lw=2, label='Atacantes'),
       Line2D([0], [0], color=NEG, lw=1.6, label='Enlace PE ↔ borde (gateway .1 de cada zona)')]
ax.legend(handles=leg, loc='lower center', bbox_to_anchor=(0.5, -0.01), ncol=3, fontsize=7.2, frameon=False)

plt.savefig('topologia_final.png', bbox_inches='tight', facecolor='white')
print('OK topologia_final.png')
