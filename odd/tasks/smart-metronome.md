# Smart Metronome (opción B)

**Objetivo:** que el click caiga sobre el beat real de la canción — tempo correcto,
compás detectado, subdivisión opcional — en vez de la cuadrícula errónea de hoy.

**Rama:** `smart-metronome` (desde `main`)

**Entrega:** una PR con los commits de cada tarea.

**Runner de tests:** `~/stemdeck-venv/Scripts/python -m pytest tests/ -x -q`

---

## Specs

### S1 — El BPM que muestra la app y el que usa el metrónomo deben ser el mismo

Evidencia del bug (job `ca9aa70e7884`, Leprous — The Silent Revelation):

```
metadata.json   bpm: 152        <- lo que muestra la app (analyze.py:370, librosa)
beats.json      bpm: 115.128    <- lo que usa el metrónomo (beatgrid.py:688, beat_this)
```

Criterio de aceptación: para un mismo job, `GET /api/jobs/<id>` y
`GET /api/jobs/<id>/beats` reportan el mismo BPM.

### S2 — La cuadrícula debe alinear los golpes reales de la batería

Medición actual del grid real (`beats.json` del job de Leprous) contra los onsets
de batería detectados:

```
747 beats en el grid, de los cuales refined: 659 (interpolados)
error mediano: 122 ms
solo 43% de los golpes caen dentro de 100 ms
confidence: 62 | interval_cv: 0.754 | irregularity: 0.491
```

Criterio de aceptación: el error mediano de alineación debe ser **< 100 ms** y al
menos **70%** de los golpes dentro de 100 ms, sobre una mezcla con batería.

### S3 — El nivel de compás debe elegirse por votación con validación

Los detectores disponibles y su resultado en el job de Leprous:

| Detector | BPM | Fuente |
|----------|-----|--------|
| librosa `beat_track` | 152.0 | `analyze.py:370` |
| autocorrelación de la envolvente | 152.0 | medida en este análisis |
| alineación a onsets de batería | 152.0 (93 ms vs 124 ms) | medida en este análisis |
| `beat_this` (transformer) | 115.128 | `beatgrid.py:688` |

La autocorrelación sobre la mezcla completa dio:

```
152.0 BPM  ac=0.5354   <- pico dominante
112.3 BPM  ac=0.4505
 89.1 BPM  ac=0.3881
```

Criterio de aceptación: cuando dos detectores independientes coinciden en un
múltiplo racional (x1, x2, x1/2) de un tercero, se adopta el de mayor soporte
(autocorrelación) y se rechaza el que quedó fuera de nivel. Un detector que
difiere en un factor no racional simple **no** se descarta por sí solo: se
reporta en el log.

### S4 — No se inventan beats sin evidencia

El grid actual reporta `refined: 659` — beats interpolados sin onset debajo.

Criterio de aceptación: los beats interpolados para rellenar huecos se marcan
en `beats.json` (campo `interpolated: true`) y el metrónomo los toca con menor
nivel, no como beats detectados. El BPM se calcula **solo** sobre beats detectados.

### S5 — Detección de compás real (meter)

Hoy `_downbeats_to_bars` deriva el compás de los downbeats de `beat_this`. En el
job de Leprous eso dio 11 barras para 345 s — incoherente con el tempo.

Criterio de aceptación: el compás se deriva de la posición de los beats fuertes
(mayor soporte de onset), no de un downbeat equivocado. Un tema en 7/8 o 5/4
produce un `beats_per_bar` estable por tramo, no un modal global.

### S6 — Subdivisión del metrónomo

Hoy el metrónomo toca una nota por beat. Para practicar licks rápidos se necesita
subdividir.

Criterio de aceptación: el usuario elige 1 (negra), 2 (corcheas) u 8 (tresillos)
clicks por beat. La subdivisión cae en la misma cuadrícula que el beat — no
desplaza la fase del tiempo 1.

### S7 — El click no se despega con cambios de tempo

Si la canción cambia de tempo, el click lo sigue sin arrastrar el error
acumulado.

Criterio de aceptación: con un cambio de tempo en la mitad de la pista, el error
mediano sigue < 100 ms en el segundo tramo.

### S8 — El metrónomo sigue siendo robusto a una pista sin batería

Un tema acústico o sin batería debe dar un click utilizable o fallar limpio, nunca
una cuadrícula a medio tiempo con 94% de confianza.

Criterio de aceptación: sin evidencia de beat, el endpoint `/beats` devuelve el
grid vacío y el frontend deshabilita el metrónomo, con un aviso.

---

## Tasks

| ID | S# | Qué | Ruta | Commit |
|----|----|-----|------|--------|
| T1 | S1,S2 | Añadir el validador de cuadrícula (error mediano + % dentro de tol) y publicarlo en `beats.json` | inline | `feat(metronome): add grid alignment validator` |
| T2 | S3 | Votación de detectores: librosa + autocorrelación + `beat_this`, con validación cruzada | inline | `feat(metronome): vote across beat detectors` |
| T3 | S4 | Marcar beats interpolados y calcular el BPM solo sobre detectados | inline | `feat(metronome): mark interpolated beats, BPM from detected only` |
| T4 | S5 | Derivar el compás de la posición de los beats fuertes | inline | `feat(metronome): derive meter from strong beats` |
| T5 | S6 | Subdivisión del click (1/2/8 por beat) | inline | `feat(metronome): add click subdivision` |
| T6 | S7 | Re-anclaje de fase en cambios de tempo | inline | `feat(metronome): re-anchor phase on tempo change` |
| T7 | S8 | Degradación limpia sin batería | inline | `feat(metronome): degrade cleanly without drums` |

**Ruta:** inline. Es un cambio entendido (7 tareas sobre un subsistema ya
mapeado), sin motivo de delegación: las superficies de edición se solapan
(beatgrid.py, beat_detect.py, click_render.py, metronome.js) y cada tarea son
decenas de líneas, no las 100+ que justificarían un writer.

**Forecast:** ~350 líneas autorizadas (adds+dels, excluyendo tests).

---

## Log

**L1** — Pedido original del usuario (verbatim):

> Necesitamos un metrónomo inteligente que detecte el beat

**L2** — El usuario eligió el alcance:

> Vamos con b

**L3** — La distinción que definió el alcance: B (rejilla inteligente con
subdivisión y compás detectado) vs C (snap a onsets reales). Se eligió B porque
practicar contra una referencia estable entrena el pulso; C arrastra al baterista.

**L4** — Evidencia recogida antes de escribir este documento (job `ca9aa70e7884`,
Leprous — The Silent Revelation, 345.3 s):

- `metadata.json`: `bpm: 152`, `tempo_stability: 95`
- `beats.json`: `bpm: 115.128`, `confidence: 62`, `interval_cv: 0.754`,
  `irregularity: 0.491`, `refined: 659`, `corrected: 0`, `bars: 11`
- `librosa.beat.beat_track` sobre `drums.wav` a 22050 Hz: **152.0**
- Autocorrelación de la envolvente: **152.0** (ac=0.5354), segundo pico 112.3
  (ac=0.4505)
- Alineación a onsets de batería: 152 BPM da 93 ms de error mediano, 115.128 da
  124 ms
- Intervalo dominante medido en la cuadrícula: 0.5158 s → 116.3 BPM
- `beats` array: 747 beats; `librosa` da 845 beats reales sobre la misma fuente
- El kick del tema da 375 golpes en 345 s (65/min) — **no marca el beat**, marca
  los tiempos fuertes; por eso un grid anclado al kick es inútil

**L5** — Lectura del código que explica el fallo:

- `app/pipeline/analyze.py:370` — `librosa.beat.beat_track` → 152 (va a
  `metadata.json`, lo que muestra la app)
- `app/pipeline/beatgrid.py:688` — `60.0 / median_interval` → 115.128 (va a
  `beats.json`, lo que usa el metrónomo)
- `app/pipeline/beat_detect.py:130` — `detect()` devuelve `(beats, downbeats,
  detector_name)`; `beat_this` es el default y `librosa` el fallback
- `app/pipeline/beatgrid.py:396` `_correct_grid_phase()` solo corrige **medio
  beat** (`half = median/2`), no un nivel de compás entero — por eso 115.128 no
  se arregla a 152
- `app/pipeline/beatgrid.py:432` `_fill_interior_gaps()` + `:307`
  `_enforce_grid_consistency()` son los que producen `refined: 659`
- `app/core/config.py:806` `BEATGRID_MAX_IRREGULARITY = 0.20` — el grid real
  tiene `irregularity: 0.491`, por encima del umbral, así que **los pasos de
  relleno y consistencia no corrieron**: los 659 refinados salen de
  `_refine_beats()`, que sí corre siempre
- `app/core/config.py:814` `BEATGRID_PHASE_FLIP_RATIO = 2.0`
- `app/core/config.py:874-875` `BEATGRID_ONSET_TOL_FRAC = 0.15`,
  `BEATGRID_ONSET_TOL_MAX = 0.07`
- Frontend: `static/js/metronome.js` lee la cuadrícula de
  `GET /api/jobs/<id>/beats` (`static/js/beatgrid.js:269`), no el `bpm` de
  `metadata.json` — por eso el click y el número de BPM están desconectados

**L6** — Estado del repo al escribir este documento:

- Rama `main`, 13 archivos modificados sin commitear (la integración de DrumSep)
- `settings.json`: `{"auto_sections": true}` (escrito a mano; el server corría con
  `false` cacheado en memoria y requiere reinicio para tomarlo)
- `tests/test_pipeline_beatgrid.py`, `tests/test_beat_detect.py`,
  `tests/test_beats_api.py`, `tests/test_click_parity.py`,
  `tests/test_click_render.py` existen y son la red de seguridad de estas tareas
