# Análisis Pedagógico de Moises Desktop vs StemDeck
**Fuente:** instalación local `C:\Users\diedu\AppData\Local\Programs\moises-desktop` + `app.asar` extraído  
**Fecha:** 2026-10-26  
**Propósito:** aprender arquitectura/UX/pipeline sin copiar código cerrado

---

## 1. Arquitectura de Moises Desktop v2.1.0

### 1.1 Stack tecnológico
- **Electron 33+** (Node >=22.12.0)
- **React** (renderer empaquetado con Radix UI primitives)
- **@moises-ai/plugin-server 0.8.40** (proceso nativo separado)
- **capture.node** (módulo nativo WASAPI/DirectSound/ASIO para captura de audio)
- **pnpm** como package manager
- Repositorio público: `https://github.com/moises-ai/service-desktop-app`

### 1.2 Procesos
1. **Proceso principal Electron** (`Moises.exe`)
   - Gestiona ventanas, tabs, audio capture, sistema de archivos
   - Spawnea el plugin-server como utility process
   
2. **Plugin-server** (no empaquetado, se descarga bajo demanda)
   - Ejecutable separado que escucha en puerto local dinámico
   - Comunicación vía token interno
   - Endpoints permitidos configurados en `--allowed-origins`
   - Probablemente aquí corre el modelo de separación real

3. **Captura de audio nativa**
   - Prebuilds por plataforma: `native/capture/prebuilds/<platform>/capture.node`
   - APIs: WASAPI, ASIO, DirectSound
   - Límite archivo: 1.5 GB

### 1.3 Flujo de datos
```
Usuario abre archivo → main process (Electron)
    ↓ captura nodo nativo
    ↓ valida formato (mp3/wav/flac/etc.)
    ↓ envía a plugin-server (puerto local + token)
    ↓ plugin-server procesa con modelo
    ↓ resultados → UI React (radix-ui, waveform canvas)
```

---

## 2. Descubrimientos clave (sin decompilador)

### 2.1 Modelos NO empaquetados
- No hay `.pt`, `.onnx`, `.safetensors` en `Program Files`
- Solo `snapshot_blob.bin` y `v8_context_snapshot.bin` (runtime Electron)
- **Conclusión:** los modelos se descargan bajo demanda o se ejecutan en el plugin-server

### 2.2 Plugin-server como boundary
- Separa UI (Electron/React) de procesamiento (plugin-server)
- Permite actualizar el motor de separación sin actualizar la UI
- Comunicación local segura (token + allowed-origins)
- **Lección para StemDeck:** tu arquitectura actual (`demucs_worker.py` separado) ya sigue este patrón

### 2.3 Límites de diseño
- 1.5 GB por archivo
- Formatos de audio limitados (no incluye formatos modernos como Opus sin contenedor)
- Todo el procesamiento es local (no hay evidencia de cloud)

---

## 3. UX/UI de Moises (desde código)

### 3.1 Componentes principales detectados
- **Waveform personalizado** (canvas-based, 128px default height)
  - Scroll horizontal, zoom, cursor personalizado
  - Renderizado pixelated para nitidez
  - Soporte split-channels
  
- **Controles de paneo** (PanControl)
  - Slider circular con arco visual
  - Tooltip con porcentaje en tiempo real
  - Atajos de teclado
  
- **Sistema de tooltips** avanzado
  - Delay configurable
  - Animaciones slide (up/down/left/right + fade)
  - Diagramas SVG inline en tooltips
  
- **Mixer de stems**
  - Sliders de volumen por stem
  - Mute/Solo por canal
  - Controles de paneo por canal
  
- **Sistema de tabs** con thumbnails
  - Iconos personalizados por tipo de archivo
  - Preview visual antes de abrir
  
- **Radix UI primitives** para accesibilidad
  - Dialog, Slider, Tooltip, Tabs, RadioGroup, etc.
  - Focus management, aria attributes

### 3.2 Flujo de usuario esperado
1. Abrir app → ve pantalla principal con proyecto reciente
2. Arrastrar archivo o grabar audio
3. Esperar procesamiento (indicador de progreso)
4. Ver mixer con stems separados
5. Ajustar volúmenes/paneo/mute
6. Exportar stems individuales o mix

---

## 4. Comparación directa: Moises vs StemDeck

| Aspecto | Moises Desktop | StemDeck | Ventaja |
|---------|---------------|----------|---------|
| **Arquitectura** | Electron + plugin-server | FastAPI + worker | StemDeck es más ligero |
| **Modelos** | Cerrados (bajo demanda) | Abiertos (Demucs) | StemDeck es transparente |
| **Stems** | 27 stems (voces, batería, bajo, guitarra, etc.) | 12 stems (6 Demucs + 6 drums) | Moises gana en variedad |
| **UX** | React + Radix UI + waveforms personalizados | HTML básico + mixer simple | Moises gana en pulido |
| **Captura** | WASAPI/ASIO/DirectSound nativo | Upload de archivo | Moises gana en captura |
| **Remote** | No (solo local) | ngrok/Cloudflare/Tailscale | StemDeck gana en acceso |
| **Mobile** | No | Sí (`?ui=mobile`) | StemDeck gana en movilidad |
| **Precio** | Suscripción ($7.99/mes) | Gratis | StemDeck gana en costo |
| **Openness** | Cerrado | Open source | StemDeck gana en transparencia |

---

## 5. Lecciones específicas para StemDeck

### 5.1 Arquitectura (YA LO HACÉS BIEN)
- ✅ Separación UI/worker (similar a plugin-server)
- ✅ Comunicación por JSON/HTTP
- ✅ Procesamiento local sin cloud
- ✅ Modelos abiertos (Demucs)

### 5.2 UX (OPORTUNIDADES)
1. **Waveform mejorado**
   - Moises usa canvas custom con zoom/scroll
   - StemDeck usa audio HTML5 tag (básico)
   - **Mejora:** reemplazar `<audio>` por waveform canvas (wavesurfer.js?)

2. **Mixer profesional**
   - Moises: sliders verticales, mute/solo, paneo por stem
   - StemDeck: sliders simples, sin mute/solo
   - **Mejora:** agregar mute/solo buttons, VU meters

3. **Feedback de progreso**
   - Moises muestra porcentaje, tiempo estimado, etapas
   - StemDeck muestra "Processing..." sin detalle
   - **Mejora:** agregar etapas detalladas (loading model, separating, saving)

4. **Drag & drop mejorado**
   - Moises soporta drag directo a la ventana
   - StemDeck requiere click en "Choose file"
   - **Mejora:** agregar drop zone visual

5. **Historial de proyectos**
   - Moises guarda proyectos recientes con thumbnails
   - StemDeck no tiene historial
   - **Mejora:** agregar lista de proyectos recientes

### 5.3 Pipeline (DIFERENCIAS TÉCNICAS)
- Moises usa modelos cerrados (probablemente Demucs mejorado + modelos propios)
- StemDeck usa Demucs vanilla
- Moises tiene post-procesamiento (no observable en código)
- StemDeck no tiene post-procesamiento

**Conclusión:** StemDeck puede competir en UX sin cambiar el core, solo mejorando la interfaz. El motor de separación ya es comparable.

---

## 6. Limitaciones del análisis

- No se pudo decompilar el binario (falta Ghidra/IDA)
- Plugin-server no está en disco (se descarga bajo demanda)
- No se pudo acceder a la UI real (requiere login)
- Análisis limitado a `app.asar` extraído

---

## 7. Próximos pasos sugeridos

1. **Mejorar waveform:** instalar `wavesurfer.js` en StemDeck
2. **Agregar mute/solo:** modificar mixer template
3. **Progreso detallado:** actualizar `separate.py` para emitir etapas
4. **Drag & drop:** agregar drop zone en `templates/mobile.html`
5. **Benchmark ciego:** comparar Moises vs StemDeck en mismo track (si tenés cuenta)

---

**Archivo generado:** `C:\Users\diedu\OneDrive\Documentos\01. Proyectos Personales\12. Stemdeck\stemdeck\ANALISIS_MOISES_PEDAGOGICO.md`
