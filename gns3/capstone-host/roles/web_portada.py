#!/usr/bin/env python3
"""Portada de los servidores web del Capstone (ROL=web).

Escribe /var/www/html/index.html: HTML + CSS sin JavaScript ni recursos externos, para que
se vea igual en un navegador normal y en uno de terminal (Chawan). Estructura de web
clásica: cabecera, menú, aviso de estado, contenido + barra lateral y pie, fondo blanco. Usa SSI (mod_include)
para mostrar la IP del cliente, su zona y la hora del servidor en cada petición.
La llama web.sh al arrancar; se puede volver a ejecutar en caliente (no necesita reiniciar
Apache, solo `apache2ctl graceful` la primera vez para activar SSI).
Pesa ~6 KB: los abonados (usuario.py) solo piden "/" y no ejecutan el JS.

Monitor en vivo (JS): si el navegador ejecuta JavaScript (en Chawan: scripting = true para
172.20.100.10/11), pide /ping.txt de a una petición cada 1 s con timeout de 10 s, como los
abonados, y muestra el estado, un contador de ms mientras espera y el historial. Para el
detector no es tráfico lento: cada petición termina en ms y recibe respuesta.
"""
import re
import socket
import subprocess

ACENTO = {"web-1": "#1f5fa8", "web-2": "#6f42c1"}  # color de la cabecera


def leer(ruta, patron, defecto):
    try:
        m = re.search(patron, open(ruta).read(), re.M)
        return m.group(1) if m else defecto
    except OSError:
        return defecto


def ip_propia():
    try:
        out = subprocess.run(["ip", "-4", "-o", "addr", "show", "eth0"],
                             capture_output=True, text=True).stdout
        return out.split()[3].split("/")[0]
    except (IndexError, OSError):
        return "?"


MONITOR_JS = """<script>
(function () {
  var n = 0, ok = 0, mal = 0, suma = 0, min = -1, max = 0, hist = [];
  function $(i) { return document.getElementById(i); }
  function fmt(ms) { return ms < 1000 ? ms + " ms" : (ms / 1000).toFixed(1) + " s"; }
  function estado(cls, txt) { var e = $("m-estado"); e.className = cls; e.textContent = txt; }
  function pintar(ultimo) {
    var prom = ok ? Math.round(suma / ok) : 0;
    $("m-cuenta").textContent = "Peticiones: " + n + " · respondidas: " + ok + " · fallidas: " + mal;
    $("m-tiempos").textContent = "Última: " + ultimo + " · mín: " + (ok ? fmt(min) : "-") +
      " · prom: " + (ok ? fmt(prom) : "-") + " · máx: " + (ok ? fmt(max) : "-");
    var h = $("m-hist");
    while (h.firstChild) h.removeChild(h.firstChild);
    for (var i = 0; i < hist.length; i++) {
      var sp = document.createElement("span");
      sp.className = hist[i];
      sp.textContent = "█";
      h.appendChild(sp);
    }
  }
  function pedir() {
    n++;
    var t0 = Date.now(), fin = false, x = new XMLHttpRequest();
    var reloj = setInterval(function () {
      if (!fin) estado("m-espera", "Petición #" + n + " esperando respuesta… " + fmt(Date.now() - t0));
    }, 200);
    function terminar(bien, texto) {
      if (fin) return;
      fin = true; clearInterval(reloj);
      var ms = Date.now() - t0;
      if (bien) {
        ok++; suma += ms; max = Math.max(max, ms); min = min < 0 ? ms : Math.min(min, ms);
        estado("m-ok", "Petición #" + n + " · " + texto + " en " + fmt(ms));
        hist.push(ms < 1000 ? "h-ok" : "h-lento");
      } else {
        mal++;
        estado("m-mal", "Petición #" + n + " · " + texto);
        hist.push("h-mal");
      }
      if (hist.length > 40) hist.shift();
      pintar(bien ? fmt(ms) : "falló");
      setTimeout(pedir, 1000);
    }
    try {
      x.open("GET", "/ping.txt?n=" + n + "&t=" + t0);
      x.timeout = 10000;
      x.onload = function () { terminar(x.status >= 200 && x.status < 400, "HTTP " + x.status); };
      x.onerror = function () { terminar(false, "error de conexión"); };
      x.ontimeout = function () { terminar(false, "SIN RESPUESTA en 10 s (timeout)"); };
      x.send();
    } catch (e) { terminar(false, "error: " + e); }
    setTimeout(function () {                    // respaldo por si no hay ontimeout
      if (!fin) { try { x.abort(); } catch (e) {} terminar(false, "SIN RESPUESTA en 10 s (timeout)"); }
    }, 10500);
  }
  estado("m-espera", "Iniciando…");
  pedir();
})();
</script>"""


def camino(*tramos):
    """Dibuja nodo ─► nodo con una etiqueta debajo de cada nodo, bien alineada."""
    arriba, abajo = "", ""
    for i, (nodo, etiqueta, flecha) in enumerate(tramos):
        abajo = abajo.ljust(len(arriba)) + etiqueta
        arriba += nodo + (flecha if i < len(tramos) - 1 else "")
    return arriba + ("\n" + abajo.rstrip() if abajo.strip() else "")


host = socket.gethostname()
ip = ip_propia()
otro = {"172.20.100.10": "172.20.100.11", "172.20.100.11": "172.20.100.10"}.get(ip, "")
acento = ACENTO.get(host, "#1f6f43")
timeout = leer("/etc/apache2/apache2.conf", r"^Timeout\s+(\d+)", "?")
workers = leer("/etc/apache2/mods-available/mpm_event.conf", r"^\s*MaxRequestWorkers\s+(\d+)", "?")
try:
    reqtimeout = subprocess.run(["a2query", "-m", "reqtimeout"], capture_output=True).returncode == 0
except OSError:
    reqtimeout = False

camino_norte = camino(("usu-N", "", " ─► "), ("acc-N", "OVS·ONOS", " ─► "),
                      ("PE-Norte", "", " ══ MPLS vía PE-Sur ══► "), ("PE-DC", "", " ─► "),
                      ("dc-1", "OVS·ONOS", " ─► "), (host, "", ""))
camino_sur = camino(("usu-S", "", " ─► "), ("sw-Sur", "VLAN 10", " ─► "),
                    ("PE-Sur", "", " ══ MPLS ══► "), ("PE-DC", "", " ─► "),
                    ("dc-1", "OVS·ONOS", " ─► "), (host, "", ""))
camino_dc = camino(("host del DC", "", " ─► "), ("dc-1/dc-2", "OVS·ONOS", " ─► "), (host, "", ""))
menu_otro = f' · <a href="http://{otro}/">Otro servidor</a>' if otro else ""
estado_rt = "activado" if reqtimeout else '<span class="alerta">desactivado</span>'

html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>{host} · Capstone Banda Ancha</title>
<style>
body {{ background: #ffffff; color: #222222; font-family: Arial, Helvetica, sans-serif; margin: 0; }}
.cabecera {{ background: {acento}; color: #ffffff; padding: 0.8em 1.5em; }}
.cabecera h1 {{ margin: 0; font-size: 1.6em; }}
.cabecera p {{ margin: 0.2em 0 0 0; color: #e8eef7; }}
.menu {{ background: #eef1f5; padding: 0.4em 1.5em; }}
.menu a {{ color: {acento}; font-weight: bold; text-decoration: none; }}
.contenido {{ padding: 0 1.5em; }}
.aviso {{ background: #e6f4ea; color: #1e6b34; padding: 0.5em 1em; margin: 1em 0; }}
h2 {{ color: {acento}; font-size: 1.15em; margin: 1em 0 0.3em 0; }}
h3 {{ color: #222222; font-size: 1em; margin: 0.8em 0 0.2em 0; }}
table.columnas {{ width: 100%; border-collapse: collapse; }}
td.principal {{ width: 62%; vertical-align: top; padding-right: 1.5em; }}
td.lateral {{ width: 38%; vertical-align: top; background: #f6f8fa; padding: 0 1em 0.8em 1em; }}
table.ficha th {{ text-align: left; vertical-align: top; color: #5f6b7a; font-weight: normal; padding-right: 1em; }}
table.ficha td {{ vertical-align: top; }}
pre.camino {{ background: #f6f8fa; color: #222222; padding: 0.5em 1em; }}
.dato {{ font-weight: bold; color: #b35900; }}
.alerta {{ font-weight: bold; color: #c62828; }}
.monitor {{ background: #f6f8fa; padding: 0.3em 1em 0.6em 1em; margin: 1em 0; }}
.monitor h2 {{ margin-top: 0.3em; }}
.monitor p {{ margin: 0.2em 0; }}
.nota {{ color: #5f6b7a; }}
.m-ok {{ background: #1e7e34; color: #ffffff; font-weight: bold; padding: 0 0.5em; }}
.m-espera {{ background: #f0ad00; color: #222222; font-weight: bold; padding: 0 0.5em; }}
.m-mal {{ background: #c62828; color: #ffffff; font-weight: bold; padding: 0 0.5em; }}
.h-ok {{ color: #1e7e34; }}
.h-lento {{ color: #f0ad00; }}
.h-mal {{ color: #c62828; }}
a {{ color: #1f5fa8; }}
.pie {{ background: #2b2f36; color: #c9d1d9; padding: 0.6em 1.5em; margin-top: 1.5em; }}
</style></head>
<body>
<!--#config timefmt="%d/%m/%Y %H:%M:%S" -->
<div class="cabecera">
<h1>{host} · Servidor web del Data Center</h1>
<p>Capstone de Redes de Banda Ancha · FIEE-UNMSM 2026-II</p>
</div>
<div class="menu"><a href="/">Inicio</a> · <a href="/server-status?refresh=2">Estado del servidor</a>{menu_otro} · <a href="/grande.bin">Descargas</a></div>

<div class="contenido">
<div class="aviso"><b>Servicio disponible.</b> La página llegó completa: tu petición cruzó la red
y el servidor tenía un worker libre para atenderla.</div>

<div class="monitor">
<h2>Monitor en vivo</h2>
<p class="nota">Tu navegador pide <b>/ping.txt</b> a {host} cada 1 s, de a una petición y con
timeout de 10 s, igual que los abonados simulados.</p>
<p>Estado: <span id="m-estado" class="m-espera">necesita JavaScript</span></p>
<p id="m-cuenta"></p>
<p id="m-tiempos"></p>
<p>Historial: <span id="m-hist"></span></p>
<noscript><p class="nota">Activa JavaScript para verlo. En Chawan:
<b>cha -o buffer.scripting=true http://{ip}/</b></p></noscript>
</div>

<h2>Camino de tu petición</h2>
<pre class="camino"><!--#if expr="-R '172.20.1.0/24'" -->{camino_norte}<!--#elif expr="-R '172.20.2.0/24'" -->{camino_sur}<!--#elif expr="-R '172.20.100.0/24'" -->{camino_dc}<!--#else -->tú ─► {host}<!--#endif --></pre>

<table class="columnas"><tr>
<td class="principal">
<h2>Qué mirar en la demo</h2>
<ol>
<li>Slowloris abre cientos de conexiones y las mantiene vivas mandando una cabecera cada pocos
segundos: ocupa los <span class="dato">{workers}</span> workers sin gastar ancho de banda.</li>
<li>Sin workers libres, <span class="alerta">esta página deja de cargar</span> (curl: HTTP 000).</li>
<li>El detector del NMS cuenta en ONOS los flujos lentos por IP de origen y, al pasar el umbral,
instala una ACL DENY: el atacante queda bloqueado en el switch de acceso.</li>
<li>Los workers atascados se liberan en ≤ <span class="dato">{timeout} s</span> y la página vuelve.</li>
</ol>
<h2>Servicios</h2>
<ul>
<li><a href="/server-status?refresh=2">Estado del servidor</a>: workers de Apache en vivo (se refresca cada 2 s).</li>
<li><a href="/grande.bin">grande.bin</a>: archivo de 5 MB para descargas largas (usuario «lento»).</li>
</ul>
</td>
<td class="lateral">
<h3>Tu conexión</h3>
<table class="ficha">
<tr><th>Cliente</th><td class="dato"><!--#echo var="REMOTE_ADDR" --></td></tr>
<tr><th>Zona</th><td><!--#if expr="-R '172.20.1.0/24'" -->Norte (SDN)<!--#elif expr="-R '172.20.2.0/24'" -->Sur (L2 legada)<!--#elif expr="-R '172.20.100.0/24'" -->Data Center<!--#elif expr="-R '127.0.0.0/8'" -->localhost<!--#else -->otra red<!--#endif --></td></tr>
<tr><th>Hora</th><td><!--#echo var="DATE_LOCAL" --></td></tr>
</table>
<h3>Ficha del servidor</h3>
<table class="ficha">
<tr><th>Nodo</th><td>{host}</td></tr>
<tr><th>IP</th><td>{ip}</td></tr>
<tr><th>Software</th><td>Apache 2.4.41</td></tr>
<tr><th>MPM</th><td>event</td></tr>
<tr><th>Workers</th><td class="dato">{workers}</td></tr>
<tr><th>Timeout</th><td class="dato">{timeout} s</td></tr>
<tr><th>reqtimeout</th><td>{estado_rt}</td></tr>
</table>
</td>
</tr></table>
</div>

{MONITOR_JS}
<div class="pie">capstone-host · ROL=web · DoS lento en una red híbrida MPLS + SDN + L2</div>
</body></html>
"""

with open("/var/www/html/ping.txt", "w") as f:   # respuesta mínima para el monitor
    f.write("pong\n")
with open("/var/www/html/index.html", "w", encoding="utf-8") as f:
    f.write(html)
