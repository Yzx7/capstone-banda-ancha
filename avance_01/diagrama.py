"""Dibuja la arquitectura propuesta del proyecto -> figuras/arquitectura_propuesta.png
Uso (cwd = avance_01):  python diagrama.py
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(10, 6.6), dpi=200)
ax.set_xlim(0, 100)
ax.set_ylim(0, 66)
ax.axis('off')

CTRL = '#1f6f3f'   # plano de control / gestión
DATA = '#1f4e9c'   # plano de datos
ATK = '#b3261e'    # atacante
GRIS = '#555555'


def caja(x, y, w, h, titulo, sub='', color=GRIS, fill='#ffffff'):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.4,rounding_size=1.2',
                                fc=fill, ec=color, lw=1.6))
    ax.text(x, y + (1.3 if sub else 0), titulo, ha='center', va='center', fontsize=9.5, weight='bold', color='black')
    if sub:
        ax.text(x, y - 1.9, sub, ha='center', va='center', fontsize=7.6, color='#222222')


def linea(p, q, color=GRIS, ls='-', lw=1.4):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=color, ls=ls, lw=lw, zorder=0)


# posiciones
ONOS = (30, 59); S1 = (50, 50); NMS = (78, 59)
V1 = (22, 34); V2 = (78, 34); V3 = (50, 20)
H2 = (8, 9); H3 = (30, 9); H4 = (88, 9)

# enlaces de gestión (control)
for p in (ONOS, NMS, V1, V2, V3):
    linea(S1, p, CTRL, '--')
# triángulo del plano de datos
for p, q in ((V1, V2), (V1, V3), (V2, V3)):
    linea(p, q, DATA, lw=2.2)
linea(V1, H2, DATA); linea(V1, H3, ATK, lw=1.8); linea(V2, H4, DATA)
linea((NMS[0] + 9, NMS[1] - 4), (V2[0] + 6, V2[1] + 3), CTRL, ':', 1.8)
ax.text(NMS[0] + 9.5, 45, 'eth1 al plano\nde datos\n(15.5.5.10)', fontsize=6.8, color=CTRL, ha='left')

caja(*ONOS, 22, 7.5, 'ONOS 2.7.0', '132.1.2.1 · fwd + ACL · REST :8181', CTRL, '#eef7f0')
caja(*S1, 10, 4.5, 'S1', '', CTRL, '#eef7f0')
caja(*NMS, 26, 7.5, 'NMS (VM)', 'Prometheus · Grafana · detector.py', CTRL, '#eef7f0')
caja(*V1, 14, 5.5, 'vSW-1', 'OVS · OF 1.3', DATA, '#eef2fb')
caja(*V2, 14, 5.5, 'vSW-2', 'OVS · OF 1.3', DATA, '#eef2fb')
caja(*V3, 14, 5.5, 'vSW-3', 'OVS · OF 1.3', DATA, '#eef2fb')
caja(*H2, 15, 6.5, 'Host-PC-2', 'cliente legítimo\n15.5.5.2', DATA, '#ffffff')
caja(*H3, 15, 6.5, 'Host-PC-3', 'atacante slowloris\n15.5.5.3', ATK, '#fdeeee')
caja(*H4, 17, 6.5, 'Host-PC-4', 'Apache 2.4 (víctima)\n15.5.5.4', DATA, '#ffffff')

# flujo del lazo de detección
ax.annotate('', xy=(ONOS[0] + 11.5, ONOS[1] + 0.8), xytext=(NMS[0] - 13.5, NMS[1] + 0.8),
            arrowprops=dict(arrowstyle='<->', color='black', lw=1.2))
ax.text(54, 55.2, '① GET /onos/v1/flows\n② POST /onos/v1/acl/rules (DENY)', ha='center', va='center', fontsize=7.6)
ax.text(50, 1.2, '③ ONOS instala la regla de descarte (FLOW_MOD) en el switch de borde del atacante',
        ha='center', fontsize=7.8, color=ATK)

ax.text(3, 50, 'Plano de control y gestión\n132.1.2.0/24', fontsize=8, color=CTRL, weight='bold')
ax.text(31, 31.6, 'Plano de datos 15.5.5.0/24', fontsize=8, color=DATA, weight='bold')

plt.tight_layout()
plt.savefig('figuras/arquitectura_propuesta.png', facecolor='white')
print('OK figuras/arquitectura_propuesta.png')
