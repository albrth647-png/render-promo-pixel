# Audio — Voz con ZONOS3-Mini

> Fecha: Diciembre 2026
> Modelo: `Zyphra/ZONOS3-Mini-transformers`
> Licencia: pesos Apache-2.0, runtime MIT.
> Reemplaza a Edge TTS (AD-005) para la voz del video promocional.

## Por qué ZONOS3-Mini

- Clona voces desde un clip corto y trae 27 voces incluidas.
- En español incluye 2 voces: **Ximena** (mujer) y **Rodrigo** (hombre).
- Corre en CPU (sin GPU) en GitHub Actions.
- Licencia Apache-2.0: se puede usar en el SaaS.

## Módulo

`promociones_de_videos/modules/audio/voice_tts.py`

- `generate_voice(text, voice, output_path, language)` carga el modelo con
  `AutoProcessor` + `AutoModelForTextToWaveform`, toma `voices/<voz>.safetensors`
  del repo de Hugging Face y guarda un WAV a 44.1 kHz.
- Si el modelo o la voz no cargan, falla con error. No usa voces externas.

## Config

En `promociones_de_videos/config.py`:

- `ZONOS3_MODEL_ID = "Zyphra/ZONOS3-Mini-transformers"`
- `VOICE_NAME = "Ximena"` (alternativa: `"Rodrigo"`)
- `VOICE_LANGUAGE = "es"`
- `VOICE_OUTPUT = "/tmp/audio/voice.wav"`
- `VOICE_TEXT = "Este estilo de video vende y se viraliza"`

## Workflow

`.github/workflows/audio-promo.yml` (`workflow_dispatch`)

1. Instala PyTorch CPU + `transformers` desde `main` de GitHub, `huggingface_hub`, `safetensors`,
   `soundfile`, `numpy`, `zyphra-textnorm` (y `pillow`).
2. Cachea el modelo (~1.8 GB) en `~/.cache/huggingface`.
3. Ejecuta `voice_tts.py` con la voz elegida (`Ximena` o `Rodrigo`).
4. Sube el artefacto `voice-wav` (`voice.wav`).

Nota: `transformers` se instala desde `main` de GitHub porque `ZacModel` y
`zonos3_mini` todavía no están en el release de PyPI (5.27.1). También se
instala `pillow` para que el processor cargue.

## Uso final (implementado)

`promociones_de_videos/assemble_video.py` hace el ensamblaje final en Actions:

1. Recibe los 900 frames (`frame_0001.png` … `frame_0900.png`), `voice.wav` y música.
2. Si no hay música, sintetiza un loop lofi propio (sin derechos) con numpy.
3. Mezcla voz (empieza a 1.0 s) + música al 26 %, normaliza a -14 LUFS.
4. Genera captions con `captions.py`: frase del guion en 2 cues y CTA
   `Comenta PIXEL` de 25 s a 30 s con animación de entrada.
5. Quema los textos con el filtro `ass` de FFmpeg y arma el MP4
   (1080×1920, 30 fps, H.264 + AAC, `-movflags +faststart`).
6. QC con `ffprobe`: resolución, fps, duración, frames y pista de audio.

El job `assemble` de `.github/workflows/render-promo-3d.yml` corre después de
los 20 chunks, descarga los artefactos `frames-chunk-*`, genera la voz y sube
`promo-mp4`.
