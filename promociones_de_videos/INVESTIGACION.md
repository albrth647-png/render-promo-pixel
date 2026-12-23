# Investigación profunda — pipeline Píxel 3D promo

> Fecha: Diciembre 2026
> Objetivo: revisar buenas prácticas actuales (2024–2026) para render 3D toon, audio, ensamblaje y publicación en TikTok Shop, y decidir mejoras concretas.

## 1. Render 3D headless (Blender 4.2 / EEVEE Next)

### Hallazgos
- EEVEE (Next) es un rasterizador GPU. **No tiene render por CPU nativo** (Blender Manual 4.2, "Limitations": *CPU Rendering: no plan to support CPU rendering*).
- En Linux headless necesita una **conexión gráfica EGL**. Sin `libEGL.so.1` aborta con exit 134 (confirmado: our run 51356409138).
- Con `libEGL` + Mesa (`llvmpipe`, rasterizador software multihilo) EEVEE corre en CPU, pero es lento.
  - Blender 4.2 headless skill (Ryzen 7 7840U): EEVEE Next ~1–2 s/frame en escenas simples.
  - Medición real reportada (1080×1920, 32 samples): EEVEE en llvmpipe = **~10 min 32 s/frame** (paraloncloud, Ubuntu 24.04, WSL2 software).
  - 512×512 EEVEE en llvmpipe: ~4–9.5 s/frame (sunfield.dev).
  - Con GPU real: 1080×1920 ~0.5–0.8 s/frame (aztech3d).
- `xvfb-run` enruta OpenGL a llvmpipe y puede fallar (`EGL_BAD_MATCH`, segfault). La ruta correcta en Linux headless es **EGL directo** con `--gpu-backend opengl` (o `vulkan`, experimental y no siempre más rápido).
- Vulkan/lavapipe: backend experimental en 4.3+; no garantiza más velocidad (reporte Blender #160269: Vulkan a veces más lento).
- Reducir coste en EEVEE: bajar **samples** (16 en vez de 32 casi no se nota), bajar resolución, desactivar raytracing y sombras suaves.

### Decisión
1. Ya migramos a EEVEE Next con `libegl1`, `libgl1`, `libgl1-mesa-dri`, `libgles2`, `libosmesa6` + `LIBGL_ALWAYS_SOFTWARE=1` y `MESA_LOADER_DRIVER_OVERRIDE=llvmpipe`. Correcto según fuentes.
2. Con llvmpipe y 1080×1920 el render sigue siendo lento (los smoke tests tardan >10 min por 15 frames). Para 900 frames:
   - **Opción A (recomendada)**: repo público → minutos ilimitados y gratuitos en Actions; los 20 chunks corren en paralelo (~4–6 h total de reloj, sin costo).
   - **Opción B**: render a 540×960 y reescalar a 1080×1920 en FFmpeg (4× menos píxeles). Calidad aceptable para toon plano.
   - **Opción C**: bajar samples a 8–12 y desactivar sombras suaves/raytracing.
   - **Opción D**: GPU runner / servicio GPU (descartado por la regla "sin tarjeta de crédito").
3. Mantener EGL directo; **no** usar `xvfb-run`.
4. Probar `--gpu-backend opengl` explícito si el backend por defecto falla.

## 2. GitHub Actions

### Hallazgos
- Límite **6 h por job** (360 min); default `timeout-minutes` = 360.
- **Repos públicos: minutos gratis e ilimitados** en runners estándar. Repos privados: cuota y cobro ($0.006/min Linux 2-core).
- Caché de dependencias: 10 GB por repo, 7 días sin uso. Artifacts aparte (se cobra almacenamiento en privado).
- `actions/upload-artifact` v4+: artifacts inmutables.

### Decisión
1. **Pasar `render-promo-pixel` a público** para minutos ilimitados (requiere confirmación del usuario; no aplicado aún).
2. Cachear el modelo de ZONOS3 y las dependencias (ya está `actions/cache` para `~/.cache/huggingface`).
3. Chunks de 45 frames: a ~40 s/frame son ~30 min por chunk, dentro del límite de 6 h.
4. Revisar si el `transformers` de GitHub `main` puede romper sin aviso: fijar commit o usar el runtime ggml (ver punto 3).

## 3. Voz (ZONOS3-Mini)

### Hallazgos
- HF `Zyphra/ZONOS3-Mini-transformers`: `AutoProcessor` + `AutoModelForTextToWaveform` (lo que usamos). En `transformers` main ya existe `Zonos3MiniForConditionalGeneration`.
- Runtime moderno oficial: **C++/ggml (MIT)**, sin Python en runtime:
  - Modelos GGUF ~1.12 GB (`zonos3-ptq.gguf` ~632 MB, `zac-keep2.gguf` ~431 MB, `spk-encoder.gguf` ~43 MB).
  - Pico de RAM ~1.4–1.6 GB en CPU.
  - Velocidad ~2× tiempo real en CPU; ~0.4–1× en VM 4-core.
  - Voces español incluidas: **Ximena** (female, `default_43e790fc116fd62a`), **Rodrigo** (male, `default_87250baa043e5bba`).
- Clonación de voz: speaker embedding (192-d) o referencia cruda.
- Requiere compilar con CMake + Rust (toolchain), ~18 min la primera vez; se puede cachear el binario.

### Decisión
1. Corto plazo: mantener ruta `transformers` (ya funciona y produce `voice.wav`), pero añadir `seed` fijo y parámetros de generación del README (temperature 0.75, top_k 80, top_p 0.69) y revisar por qué las corridas se cancelaban (probable preemption de Actions, no OOM: el modelo pesa ~1.4 GB).
2. Medio plazo (más moderno y robusto): migrar a **ggml CLI** si la ruta Python presenta fallos o x10 memoria. Cachear binario + GGUF.

## 4. Expresiones faciales (shape keys)

### Hallazgos
- Método correcto: `obj.shape_key_add(name="Basis")`, `sk = obj.shape_key_add(name="Smile")`, mover `sk.data[i].co`, y animar `key_blocks["Smile"].value` con `keyframe_insert(data_path="value", frame=...)`.
- Los shape keys guardan solo posiciones de vértices existentes; la topología debe estar cerrada antes de crearlos.
- Para parpadeo/wink, escalar el objeto del ojo o usar un shape key es válido.

### Decisión
- Implementado: shape keys reales en la boca (`smile`, `frown`, `open`) + wink escalando el ojo. Confirmado como el patrón estándar.

## 5. Cel-shading real

### Hallazgos
- Guía oficial Blender 4.2: `Diffuse BSDF → Shader to RGB → ColorRamp (Constant)` es el patrón para toon shader.
- `Shader to RGB` es **solo EEVEE** (no Cycles).
- `Emission` evita que la iluminación PBR vuelva a afectar el color plano; el color final sale directo de la ColorRamp/Mix.

### Decisión
- Implementado: `Diffuse → Shader to RGB → ColorRamp (CONSTANT, 2 pasos) → MixRGB (shade/lit) → Emission → Output`, y outline con `Emission` oscuro.

## 6. Video para TikTok Shop

### Hallazgos
- TikTok: **hook en los primeros 3 s** (core message) y hook completo hasta 6 s. El producto debe verse en el primer segundo; imagen, texto y voz deben apuntar al mismo mensaje.
- Estructura: **Hook → Prueba/Demo → CTA claro**. Evitar intros, logos o saludos.
- Textos/captions dentro de **safe zones**; exportar 1080×1920; captions quemados (mute-first).
- No meter el CTA solo en los últimos 3 s; introducirlo cuando sea relevante y cerrar con instrucción clara.
- Datos de 19 videos virales: formato sin cara ~13.5 s; con creador ~48 s. Nuestro plan es 30 s.

### Decisión
1. Mantener 1080×1920 y captions quemados (ya cumplido).
2. Revisar guion: hoy la frase va de 1 s a ~3.5 s y el CTA de 25–30 s; hay ~21 s sin texto. Añadir subtítulos/claims a lo largo del video y un hook visual en los primeros 3 s.
3. CTA único y claro; evitar un segundo CTA.

## 7. Estado real de los runs

- `51357032387` (código previo a cel-shading): en render (>10 min, 15 frames). Evidencia del cuello de botella EEVEE+llvmpipe.
- `51359307023` (cel-shading + expresiones + limpieza): en render.
- Repo `render-promo-pixel`: **privado** actualmente.

## 8. Próximos pasos propuestos

1. Pasar el repo a público (minutos ilimitados) o aceptar el costo.
2. Bajar resolución de render a 540×960 y reescalar en FFmpeg si el tiempo sigue alto.
3. Revisar guion/ritmo del video (hook en 0–3 s, texto a lo largo, CTA final).
4. Evaluar migrar la voz a ggml si la ruta transformers vuelve a fallar.
5. Esperar y revisar los dos smoke tests; comparar tiempo por frame con/sin cel-shading.

## 9. Fuentes

- Blender Manual 4.2 — EEVEE Limitations: https://docs.blender.org/manual/en/4.2/render/eevee/limitations/limitations.html
- Blender Manual 4.2 — Shader to RGB: https://docs.blender.org/manual/en/4.2/render/shader_nodes/converter/shader_to_rgb.html
- Blender Manual 4.2 — Color Ramp: https://docs.blender.org/manual/en/4.2/render/shader_nodes/converter/color_ramp.html
- Blender Manual 4.2 — Sampling: https://docs.blender.org/manual/en/4.2/render/eevee/render_settings/sampling.html
- Blender Manual — Command line arguments: https://docs.blender.org/manual/en/4.2/advanced/command_line/arguments.html
- blenderapi.com — Headless Blender: https://blenderapi.com/render-glossary/compute/headless-blender
- sunfield.dev — Headless Blender 4.5 EGL: https://sunfield.dev/blog/headless-blender-4-5-docker-egl-optix
- paraloncloud — EEVEE slow on CPU: https://paraloncloud.com/resources/blender-eevee-docker-wsl2-renders-on-cpu
- irendering.net — EEVEE headless dilemma: https://irendering.net/eevee-next-headless-dilemma-cloud-render-farm-guide/
- aztech3d — EEVEE benchmark: https://aztech3d.com/en/guides/eevee-render-benchmark-8gb-laptop/
- GitHub Docs — Actions limits: https://docs.github.com/en/actions/reference/limits
- GitHub Docs — Billing and usage: https://docs.github.com/en/actions/concepts/billing-and-usage
- GitHub Docs — Runner pricing: https://docs.github.com/en/billing/reference/actions-runner-pricing
- HF — ZONOS3-Mini-transformers: https://huggingface.co/Zyphra/ZONOS3-Mini-transformers
- HF — ZONOS3-Mini-hf: https://huggingface.co/Zyphra/ZONOS3-Mini-hf
- ZONOS3-Mini ggml README: https://github.com/Zyphra/ZONOS3-Mini/blob/main/servers/ggml/README.md
- HF voices Spanish: https://huggingface.co/Zyphra/ZONOS3-Mini/blob/main/gguf/voices/README.md
- Blender StackExchange — shape keys con Python: https://blender.stackexchange.com/questions/111661/creating-shape-keys-using-python
- Blender StackExchange — animar shape keys: https://blender.stackexchange.com/questions/324735/how-to-animate-shape-keys-using-python-scripting
- TikTok for Business — Best practices: https://ads.tiktok.com/business/en/blog/tiktok-short-video-best-practice
- TikTok Shop Academy — Shoppable video structure: https://seller-us.tiktok.com/university/course?content_id=5970955314661162
- Playhead — TikTok Shop videos: https://tryplayhead.com/blog/how-to-make-tiktok-shop-videos
- Pear Growth — TikTok Shop hooks: https://www.peargrowth.com/blog/tiktok-shop-video-hooks-hook-rate
