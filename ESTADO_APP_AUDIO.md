# StemDeck — Estado pausado (2026-10-27)

## Ubicación del proyecto
- **Ruta actual:** `C:\Users\diedu\OneDrive\Documentos\01. Proyectos Personales\12. Stemdeck\stemdeck`
- **Ruta antigua:** `C:\Users\diedu\stemdeck` (ya no usar; eliminar cuando el servidor esté apagado)

## Server
- **Comando:** `cd "C:\Users\diedu\OneDrive\Documentos\01. Proyectos Personales\12. Stemdeck\stemdeck" && ~/stemdeck-venv/Scripts/uvicorn.exe app.main:app --host 0.0.0.0 --port 8000`
- **Nota:** `run.sh` no sirve en Windows porque espera `.venv/bin/uvicorn`
- **PID actual:** 45600
- **Puerto:** 8000

## Modelo Demucs
- **Default anterior:** `htdemucs_6s`
- **Default actual:** `htdemucs_6s` (restaurado)
- **Fallback configurable:** `STEMDECK_DEMUCS_FALLBACK=repro_mdx_a_time_only`
- **Cambio pendiente:** decidir si queda como default global o solo como fallback por tema

## Red / Mobile
- **Wi-Fi:** `KIKA 5G 2` → seteado a `Private`
- **Firewall:** regla `StemDeck LAN 8000` creada (TCP 8000, LocalSubnet, Any, Allow)
- **Mobile UI:** verificada en `http://192.168.100.5:8000/?ui=mobile`
- **Tailscale:** también funciona por `http://100.70.124.103:8000`

## Comparación de modelos (Vampire from Nazareth)
- **Fragmento evaluado:** segundos 90-135 y 150-195
- **Mejor resultado percibido:** `repro_mdx_a_time_only` en Vampire from Nazareth
- **Enter Sandman:** `htdemucs_6s` con stem `guitar` explícito sigue sonando mejor
- **Clips generados:** limpiados de `jobs/`

## Próximos pasos
1. Retestar pipeline completo después del cambio de modelo
2. Decidir estrategia de modelo por defecto vs por tema
3. Evaluar si `repro_mdx_a_time_only` mejora temas densos donde la guitarra queda oculta

## Notas técnicas
- `mdx_q` requiere `diffq` (no instalado), se salteó
- `repro_mdx_a_time_only` no tiene stem `guitar` separado; produce `drums`, `bass`, `other`, `vocals`
- Para comparación, se usó el stem `other` como proxy de guitarra en modelos de 4 stems
- **Carpeta `C:\Users\diedu\stemdeck` debe eliminarse** cuando el servidor esté apagado
