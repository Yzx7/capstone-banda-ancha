# `evaluar()` explicada — `detector.py:52-78`

**En una línea:** en cada ciclo (cada T = 5 s) recibe una "foto" de los flujos que ONOS tiene instalados,
la compara con lo que recordaba del ciclo anterior y devuelve, **por IP de origen**, cuántas conexiones
están **vivas** y cuántas de ellas son **lentas**.

## 1. Qué entra

```python
def evaluar(memoria, ida, vuelta, ahora, p):
```

| Parámetro | Tipo Python | Equivalente TS | Qué es |
|---|---|---|---|
| `ida` | `dict[tuple, tuple]` | `Map<string, [life, bytes]>` | Flujos **cliente → servidor:80** |
| `vuelta` | `dict[tuple, int]` | `Map<string, bytes>` | Flujos **servidor:80 → cliente**, con la misma clave |
| `memoria` | `dict[tuple, tuple]` | `Map<string, [bytes, tCambio, edadCambio]>` | Estado que **sobrevive entre ciclos** (se muta dentro) |
| `ahora` | `float` | `number` | `time.time()`, en segundos Unix |
| `p` | `dict` | `{T, VIVO, D, R, RESP, N}` | Umbrales |

La clave `k` es una **tupla** `(src_ip, dst_ip, sport, dport)`, por ejemplo
`("172.20.1.66", "172.20.100.10", 57102, 80)`: la conexión TCP exacta (el 4-tupla). En Python una tupla
puede ser clave de un dict; en JS sería algo como `` `${src}|${dst}|${sport}|${dport}` `` como clave de un `Map`.

Esos datos los arma `separar()` a partir del JSON de `GET /onos/v1/flows`:

- **`life`**: segundos desde que ONOS instaló el flujo. Como `fwd` instala un flujo por conexión, es
  prácticamente la **edad de la conexión TCP**.
- **`bytes`**: contador acumulado del switch para ese flujo (cabeceras incluidas).
- La misma conexión puede aparecer en varios switches (acc-N, dc-1…): se queda con el máximo.

## 2. La función traducida a TS

```ts
function evaluar(memoria, ida, vuelta, ahora, p) {
  const lentos = {}, vivos = {};

  for (const [k, [life, b]] of ida) {
    const prev = memoria.get(k);

    if (prev === undefined) {
      // primera vez que vemos esta conexión
      memoria.set(k, life <= 2 * p.T
        ? [b, ahora, life]                 // es nueva de verdad
        : [b, -Infinity, -1]);             // ya era vieja (el detector recién arrancó)
    } else if (b > prev[0]) {
      memoria.set(k, [b, ahora, life]);    // creció: guardo cuándo y a qué edad
    }

    const [, tCambio, edadCambio] = memoria.get(k);
    if (ahora - tCambio > p.VIVO) continue;            // quieta hace > 25 s → muerta

    const src = k[0];
    vivos[src] = (vivos[src] ?? 0) + 1;

    if (edadCambio >= p.D                              // sigue mandando con > 20 s de vida
        && b / Math.max(life, 1) < p.R                 // a < 50 B/s de media
        && (vuelta.get(k) ?? 0) < p.RESP) {            // y el server le devolvió < 2000 B
      lentos[src] = (lentos[src] ?? 0) + 1;
    }
  }

  for (const k of [...memoria.keys()])                 // limpiar conexiones que ya no existen
    if (!ida.has(k)) memoria.delete(k);

  return [lentos, vivos];
}
```

Equivalencias de sintaxis Python que aparecen:

| Python | JS / TS |
|---|---|
| `for k, (life, b) in ida.items():` | `for (const [k, [life, b]] of ida)` |
| `memoria.get(k)` → `None` si no existe | `map.get(k)` → `undefined` |
| `X if cond else Y` | `cond ? X : Y` |
| `float("-inf")` | `-Infinity` |
| `_, t_cambio, edad_cambio = memoria[k]` | `const [, tCambio, edadCambio] = ...` (`_` = "lo ignoro") |
| `lentos.get(src, 0) + 1` | `(lentos[src] ?? 0) + 1` |
| `for k in list(memoria):` | `for (const k of [...map.keys()])` (copia, porque no se puede borrar mientras se itera) |

## 3. Paso a paso

### a) Memoria: ¿cuándo creció por última vez?

El switch solo da contadores **acumulados**. Para saber si una conexión sigue activa hay que compararlos
con el ciclo anterior. Por eso `memoria[k]` guarda tres cosas:

- `bytes`: el último valor visto;
- `t_cambio`: **cuándo** creció por última vez (hora del reloj);
- `edad_cambio`: **qué edad tenía la conexión** cuando creció por última vez (su `life` en ese momento).

Si `b > prev[0]`, la conexión mandó algo en estos 5 s y se actualiza la memoria; si no creció, la memoria
se queda como estaba.

**Caso del arranque:** si el detector se reinicia y encuentra una conexión con `life` > 10 s (`2·T`), no sabe
cuándo mandó su último byte. Pone `t_cambio = -inf`, y como `ahora - (-inf) = inf > VIVO`, la conexión
cuenta como no viva hasta que la vea crecer. Así se evitan falsos positivos al arrancar.

### b) Filtro "vivo"

```python
if ahora - t_cambio > p["VIVO"]: continue
```

Cuando una conexión TCP se cierra, su flujo **sigue en el OVS** hasta que vence el idle timeout, pero sus
bytes ya no suben. Si lleva más de 25 s sin crecer, se descarta. Lo que queda son conexiones que
**realmente siguen enviando**; esas se cuentan en `vivos[src]`.

### c) La firma low-and-slow (tres condiciones a la vez)

| Condición | Código | Qué detecta |
|---|---|---|
| **Persistencia** | `edad_cambio >= D` (20 s) | La conexión **siguió mandando bytes cuando ya tenía 20 s o más de vida**. Un navegador normal pide, recibe y termina en milisegundos: nunca crece a esa edad. |
| **Tasa baja** | `b / max(life,1) < R` (50 B/s) | Tasa media de toda su vida (`max(life,1)` evita dividir entre 0). Slowloris manda unos 20–60 B cada 10 s. |
| **Sin respuesta** | `vuelta.get(k,0) < RESP` (2000 B) | El servidor **no le devolvió contenido**, porque la petición nunca termina (le falta el `\r\n\r\n`). Por esa vuelta solo pasan ACKs. |

Ojo: se usa `edad_cambio` y no `life`. No basta con que la conexión sea vieja: tiene que estar **viva y
vieja a la vez**. Una conexión keep-alive inactiva es vieja, pero no crece, así que no cumple.

### d) Limpieza

Al final se borran de `memoria` las claves que ya no vienen en `ida`, porque ONOS eliminó el flujo. Sin
esto la memoria crecería sin límite durante un ataque de miles de conexiones.

## 4. Los tres perfiles de tráfico

| Perfil | Persistencia | Tasa < 50 B/s | Vuelta < 2000 B | ¿Lento? |
|---|---|---|---|---|
| **usu-N1** (navegador normal) | ✗, dura < 1 s | — | ✗, recibe la página | No |
| **lento-S** (usuario con mala conexión) | ✓ | ✓ | **✗, sí recibe datos** | No |
| **atk-N** (Slowloris) | ✓, cabecera cada 10 s | ✓ | ✓, solo ACKs | **Sí** |

La tercera condición es la que salva a lento-S: su conexión es lenta y larga igual que la del atacante,
pero el servidor sí le responde.

## 5. Qué se hace con el resultado

`evaluar` es **lógica pura**: no hace llamadas de red ni escribe logs. Por eso `replay.py` puede
reejecutarla sobre flujos grabados para probar otros umbrales. La decisión se toma fuera, en `servicio()`
(`detector.py:180-194`):

- El primer flujo lento de un origen genera el evento `sospecha`.
- Si `lentos[src] >= N`, se hace `POST /onos/v1/acl/rules` con `{"srcIp": "<ip>/32", "action": "DENY"}`,
  salvo que la IP esté en la lista blanca (`BLANCA`) o que el detector esté en `MODO=observar`.
  N vale 40 por defecto en el código, pero en la demo es **80**, porque así está en `/etc/default/detector`.
- Cada ~30 s compara con las reglas ACL vigentes en ONOS: si alguien borró una a mano, el origen se vuelve
  a vigilar.

**En la demo (2026-12-08):** a las 14:29:46 atk-N tenía 406 conexiones vivas y 317 lentas. Como 317 ≥ 80, el
detector hizo el POST y ONOS respondió HTTP 201. Eso fue 28 s después de iniciar el ataque, que encaja con
D = 20 s más uno o dos ciclos de 5 s.
