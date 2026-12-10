# Prompts para los íconos de «Capstone-Hibrida»

Mismo estilo que los de la tarea de ONOS (`practicas/tarea_06_SDN_ONOS/gns3/iconos_prompts.md`):
caricatura vectorial plana, contornos negros gruesos y fondo transparente.

**Flujo:** generar la imagen → quitar el fondo si sale blanco → guardarla con el **nombre exacto** en
`proyecto_capstone/gns3/iconos_originales/` → `python iconos.py`. El script la reduce, la sube al
servidor GNS3, la asigna a los nodos y vuelve a rotular. Con `python iconos.py --listar` se ve
cuáles faltan. Basta con unos 1024 px. El script recorta el margen transparente y la ajusta al
tamaño del nodo.

Ya existen y están aplicados: `ONOS_2.7.0.png` (ONOS), `OPEN_VSWITCH.png` (acc-N, dc-1, dc-2) y
`UBUNTU_20.04_SERVER.png` (usu-N1, usu-N2, usu-S1, y de respaldo en los demás hosts).

Base común de las laptops (es la misma de los íconos de Ubuntu y ONOS, así todos los hosts
combinan). Va al inicio de los prompts 5–9:

> Flat vector illustration of a laptop seen straight from the front, slightly open, dark charcoal
> gray rounded body with a light gray keyboard and trackpad, thick black outlines, clean cartoon
> style, centered, square 1:1, transparent background, no shadow.

---

## 1. Routers del núcleo → `ROUTER_C7200.png` (descartado: los routers quedan con el ícono por defecto de GNS3)

```
Flat vector illustration of a Cisco 7200 series rack-mount router seen from the front at a slight
three-quarter angle: a wide dark navy-blue and silver metal chassis about 3U high, with port
adapter slots, a row of small gigabit Ethernet ports with green link LEDs, two power supply
handles on the right and a small LCD status panel. On the left of the front panel a white label
with the text "7200 MPLS" in dark blue. A small orange badge on top with a circular arrows router
symbol. Clean cartoon style with thick dark outlines, wide aspect ratio about 2:1, centered on a
transparent background, no shadow, no other text, no watermark.
```

## 2. Switch de la zona Sur (sw-Sur, IOSvL2) → `SWITCH_IOSVL2.png`

Distinto del OVS a propósito: es el switch L2 "legado" que se endurece en la Capa 3.

```
Flat vector illustration of a 1U rack-mount Layer 2 access switch seen from the front at a slight
three-quarter angle, long horizontal dark blue-gray metal chassis with rack ears, one row of 24
small black RJ45 ports with tiny amber and green LEDs, two uplink ports on the right. On the left
of the front panel a white rounded label with the text "L2 · IOSv" and a small golden padlock
icon (meaning port security). Clean cartoon style with thick dark outlines, wide aspect ratio
about 3:1, centered on a transparent background, no shadow, no other text, no watermark.
```

## 3. Estación de gestión (NMS) → `NMS_UBUNTU_22.04.png`

Laptop porque es una VM con escritorio y monitoreo. Usa la base común:

```
[base común] The screen shows a Grafana-style monitoring dashboard on a dark background: three
small line charts (one green, one orange climbing sharply, one blue), a red gauge and a small
table. In the top left corner of the screen the orange Ubuntu circle-of-friends logo with the text
"ubuntu 22.04", and in the top right the orange Grafana sun logo and the red Prometheus torch
logo. Below the charts the label "NMS · SNMPv3" in white. Crisp text, no extra words, no
watermark.
```

## 4. Servidores web (web-1, web-2) → `SERVIDOR_WEB_APACHE.png`

```
Flat vector illustration of a compact tower server seen from the front at a slight three-quarter
angle, light silver-gray metal case with a dark front grille, two drive bays with green activity
LEDs and a blue power button. On the front a white rounded label with the red-orange-purple
Apache feather logo and the text "Apache 2.4". A small blue globe with "HTTP" floating at the top
right. Clean cartoon style with thick dark outlines, square 1:1, transparent background, no
shadow, no other text, no watermark.
```

## 5. Servidor de video (srv-video) → `SERVIDOR_VIDEO.png`

```
Flat vector illustration of a compact tower server seen from the front at a slight three-quarter
angle, light silver-gray metal case with a dark front grille, two drive bays with green activity
LEDs. On the front a white rounded label with a red play-button triangle inside a film-strip
frame and the text "Video". Small sound and signal waves coming out of the top right corner.
Clean cartoon style with thick dark outlines, square 1:1, transparent background, no shadow, no
other text, no watermark.
```

## 6. Atacante Slowloris (atk-N) → `ATACANTE_SLOWLORIS.png`

```
[base común] The screen shows a dark terminal with red and white monospace text lines like
"slowhttptest -c 400 -H -r 50" and "connections: 400 pending", a blinking cursor. In the center
of the screen a cute cartoon slow loris (big round eyes, wearing a small black hood) holding a
red hourglass. In the upper right a small red warning triangle and the text "Slow DoS" in red.
Crisp text, no extra words, no watermark.
```

## 7. Atacante de Capa 2 (atk-L2) → `ATACANTE_L2.png`

```
[base común] The screen shows a dark terminal with green monospace text lines like
"scapy> sendp(Ether(src=RandMAC()))" and "ARP reply 172.20.2.1 is-at ...", a blinking cursor. In
the center of the screen a red hooded hacker silhouette in front of a small switch icon with
broken chain links. In the upper right a small red warning triangle and the text "L2 Attack" in
red. Crisp text, no extra words, no watermark.
```

## 8. Usuario lento (lento-S) → `USUARIO_LENTO.png`

Es el usuario legítimo con enlace de 256 kbit/s, el que el detector **no** debe bloquear.

```
[base común] The screen shows a web browser with a page still loading: a half-filled progress bar,
a spinning loading circle and a gray placeholder image. A small green turtle wearing headphones
sits in the bottom right corner of the screen. At the top of the screen a green shield with a
check mark and the text "256 kbit/s" in white. Crisp text, no extra words, no watermark.
```

## 9. Cliente de video (vid-N) → `CLIENTE_VIDEO.png`

```
[base común] The screen shows a video player playing a colorful landscape video, with a red
progress bar, play/pause controls and a small "HD" badge. At the top of the screen the text
"Video · RSVP-TE" in white on a dark bar. Crisp text, no extra words, no watermark.
```

---

## Consejos

- Si el generador deforma un logo (Apache, Grafana, Prometheus, Ubuntu), pide solo el texto, sin
  el logo, o pega el logo oficial encima.
- Si sale con fondo blanco o a cuadros falso, quítalo antes de guardar: el canal alfa debe ser
  transparente de verdad, porque el script recorta usando la transparencia.
- Para que el lienzo se vea parejo, todas las laptops deben salir del mismo tamaño y en el mismo
  ángulo que `UBUNTU_20.04_SERVER.png`.
