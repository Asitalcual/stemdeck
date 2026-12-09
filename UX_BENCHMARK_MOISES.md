# UX Benchmark: Moises Desktop vs StemDeck
**Objetivo:** mejoras concretas para StemDeck inspiradas en Moises, priorizadas por impacto/esfuerzo

---

## 1. Comparación lado a lado

| Feature | Moises Desktop | StemDeck | Gap |
|---------|---------------|----------|-----|
| **Waveform** | Canvas custom con zoom/scroll, pixelated rendering, split-channels | `<audio>` tag nativo | Alto |
| **Mixer** | Sliders verticales, mute/solo, pan por stem, VU meters | Sliders horizontales simples | Alto |
| **Progreso** | Porcentaje, tiempo estimado, etapas (loading model, separating, saving) | "Processing..." sin detalle | Medio |
| **Drag & Drop** | Drop zone visual, drag directo a ventana | Click en "Choose file" | Medio |
| **Historial** | Proyectos recientes con thumbnails | No existe | Bajo |
| **Tooltips** | Diagramas SVG inline, delay configurable | No tiene | Bajo |
| **Tabs** | Sistema de tabs con thumbnails, drag reorder | No aplica | Bajo |
| **Mobile** | No tiene (solo desktop) | `?ui=mobile` responsive | Ventaja StemDeck |
| **Remote** | No tiene | ngrok/Cloudflare/Tailscale | Ventaja StemDeck |
| **Openness** | Cerrado | Abierto (Demucs) | Ventaja StemDeck |

---

## 2. Mejoras priorizadas

### 🔥 Alta prioridad (impacto alto, esfuerzo bajo)

#### 2.1 Progreso detallado por etapas
**Moises hace:** muestra "Starting...", "Loading model...", "Separating...", "Saving...", con porcentaje y tiempo estimado.

**StemDeck actual:** solo "Processing..."

**Mejora propuesta:**
```python
# En separate.py, emitir etapas:
{
  "stage": "loading_model",
  "model": "htdemucs_6s",
  "progress": 0
}
{
  "stage": "separating",
  "progress": 45,
  "eta": "12s"
}
{
  "stage": "saving",
  "stem": "drums",
  "progress": 80
}
{
  "stage": "done",
  "progress": 100
}
```

**Impacto:** usuario sabe qué está pasando, reduce perceived wait time.

---

#### 2.2 Drag & drop visual
**Moises hace:** drag directo a ventana, highlight de drop zone, feedback visual.

**StemDeck actual:** click en botón "Choose file"

**Mejora propuesta:**
- Agregar drop zone en `mobile.html` con:
  - `dragover` → highlight borde
  - `dragleave` → quitar highlight
  - `drop` → enviar archivo
- Mostrar icono de archivo + nombre durante drag

**Impacto:** UX más moderna, reduce friction.

---

### ⚡ Media prioridad (impacto medio, esfuerzo medio)

#### 2.3 Waveform con wavesurfer.js
**Moises hace:** canvas custom con zoom/scroll horizontal, cursor, renderizado pixelated, split-channels.

**StemDeck actual:** `<audio controls>` nativo

**Mejora propuesta:**
```html
<!-- Reemplazar <audio> por wavesurfer -->
<div id="waveform"></div>
<script>
  const ws = WaveSurfer.create({
    container: '#waveform',
    waveColor: '#4ade80',
    progressColor: '#10b981',
    cursorColor: '#fff',
    barWidth: 2,
    height: 128,
    scrollParent: true
  });
  ws.load('/api/jobs/{id}/audio');
</script>
```

**Impacto:** profesionalismo visual, permite click-to-seek, sincronización con mixer.

---

#### 2.4 Mixer mejorado
**Moises hace:** sliders verticales, mute/solo buttons, pan por stem, VU meters.

**StemDeck actual:** sliders horizontales, sin mute/solo.

**Mejora propuesta:**
- Sliders verticales (CSS `writing-mode: vertical-lr`)
- Botones Mute/Solo por stem
- Indicador de paneo (L/R)
- VU meter simple (opcional)

**Impacto:** funcionalidad profesional, control total por stem.

---

### 💡 Baja prioridad (impacto niche, esfuerzo medio/alto)

#### 2.5 Historial de proyectos
**Moises hace:** proyectos recientes con thumbnails, preview visual.

**StemDeck actual:** no existe.

**Mejora propuesta:**
- Guardar últimos 10 jobs en localStorage
- Mostrar lista con: nombre archivo, fecha, duración, thumbnail waveform
- Click para reabrir

**Impacto:** UX pulida, pero no crítico.

---

#### 2.6 Tooltips educativos
**Moises hace:** tooltips con diagramas SVG inline, delay configurable.

**StemDeck actual:** no tiene.

**Mejora propuesta:**
- Tooltip en cada stem explicando qué es (ej: "drums: batería y percusión")
- Mini diagrama de frecuencia mostrando rango del stem
- Delay 500ms, animación slide-up

**Impacto:** educativo, reduce confusión de usuarios no técnicos.

---

## 3. Orden de implementación recomendado

1. **Progreso detallado** (1-2 horas) → impacto inmediato
2. **Drag & drop visual** (1 hora) → UX moderna
3. **Waveform con wavesurfer.js** (3-4 horas) → profesionalismo
4. **Mixer mejorado** (4-6 horas) → funcionalidad core
5. **Historial** (2-3 horas) → pulido final
6. **Tooltips** (2-3 horas) → cherry on top

---

## 4. Lección clave

Moises Desktop es **más pulido** pero no es *técnicamente superior*. La diferencia está en:
- Detalles de UX (progreso, drag&drop, feedback)
- Diseño profesional (dark theme, sliders verticales)
- Información al usuario (tooltips, tooltips, tooltips)

StemDeck puede competir **sin cambiar el motor de separación**, solo mejorando la interfaz.

**Ventaja competitiva de StemDeck:**
- Open source (transparencia)
- Mobile responsive (`?ui=mobile`)
- Remote access (ngrok/Cloudflare)
- Gratis vs suscripción $7.99/mes

---

**Archivo generado:** `C:\Users\diedu\OneDrive\Documentos\01. Proyectos Personales\12. Stemdeck\stemdeck\UX_BENCHMARK_MOISES.md`
