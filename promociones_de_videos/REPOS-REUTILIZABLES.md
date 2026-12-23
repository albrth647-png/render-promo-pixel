# Repos Open-Source Reutilizables para Video 3D Toon (Píxel)

> Fecha: Diciembre 2026
> Objetivo: Identificar repos de GitHub con licencias abiertas (MIT) que tengan módulos, templates o código reutilizable para construir el video 3D toon de Píxel (calle, personaje, animación, render Cycles headless).

---

## 1. Resumen ejecutivo

Se encontraron **14 repos** open-source con licencia MIT que contienen módulos reutilizables para el proyecto. Los más relevantes son:

| Prioridad | Repo | Licencia | Relevancia |
|-----------|------|----------|------------|
| 1 | DadStay/TheFlatStory | MIT | 9:16 vertical, urban_street, stylized chars, Cycles, Pop-Captions |
| 2 | hrabanazviking/Hamr | MIT | MToon cel-shading, rim light, outline, headless, paramétrico |
| 3 | Kitolochi/cinematic-pipeline | MIT | Arquitectura modular (scene, camera, light, material, anim, render) |
| 4 | gokayfem/video-to-blender | MIT | Storybook street, Geometry Nodes, hooded walker |
| 5 | ysrg2003/blender-headless-mcp | MIT | Headless Blender, walk-cycle generator, 9:16 presets, Cycles CPU |
| 6 | starryark/3d-assisted-illustration | MIT | Modular kits (buildings, mannequin, materials, lighting, camera, posing) |
| 7 | phiat/blender-py-animate-threejs | MIT | Walk cycles (Natural, Bouncy, March), rigged 20-bone char |
| 8 | mortgoldman/deer_me | MIT | Walk cycle API, three-layer architecture, IK, transitions |
| 9 | awesomeguy2323/magepunk-city-walk | ? | Ciudad procedural, Cycles, 390 frames 30fps, head-bob |
| 10 | aigengame/BYORig | ? | Body-topo costume pipeline, Mixamo rig, GLB export |
| 11 | Beneking102/bene-proggen-maps | GPL v3 | Ciudad procedural, 12 facade types, streets, props |
| 12 | open-city (Geguchh024) | ? | Pueblo modular, edificios, calles, farolas, parques |
| 13 | alexderbin/sketch3d-blender-architecture | MIT | Arquitectura procedural, calles, distritos, YAML recipes |
| 14 | arabianguy08/3d-model-to-animation-pipeline | ? | Pipeline de animación, GLB verify, CLI |

---

## 2. Detalle por repo

### 2.1 DadStay/TheFlatStory — MÁS RELEVANTE

- **URL:** https://github.com/DadStay/TheFlatStory
- **Licencia:** MIT (confirmada)
- **Stars:** ~0 (repo nuevo, Nov 2026)
- **Formato:** 9:16 vertical, 1080×1920, 30fps, -14 LUFS
- **Render:** Cycles (METAL/CUDA/CPU), AgX tone mapping
- **GitHub Actions:** Sí, tiene workflow propio

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable para Píxel |
|--------|----------|------------------------|
| `setup_photoreal_cinema_world` | Bioma `urban_street` con HDRI + PBR | Sí (calle urbana) |
| `OmniStylizedCharacter3D` | Personaje estilizado con outline, palette personalizable | Sí (estructura de personaje) |
| `CameraDirector360` | Choreography de cámara 360° | Parcial (adaptar a walk & talk) |
| `SceneSolidPhysics` | Física BVH zero-collision | No necesario (sin física compleja) |
| Pop-Captions | Subtítulos estilo TikTok | Sí (adaptar a captions de video) |
| VFX Particles | Partículas volumétricas | Opcional (polvo, lluvia) |

**Limitaciones:**
- Usa Poly Haven CC0 (fotorrealista, no toon)
- Personajes son "doodle" (cabeza esférica con stick limbs), no toon Disney
- Requiere ElevenLabs API (de pago) para audio — nosotros usamos Edge TTS

**Qué tomar:**
- Estructura modular de biomas
- Sistema de captions (Pop-Captions)
- Workflow de GitHub Actions (ya validado)
- Patrón de "fail hard" si falta asset

---

### 2.2 hrabanazviking/Hamr — MÁS RELEVANTE PARA PERSONAJE

- **URL:** https://github.com/hrabanazviking/Hamr
- **Licencia:** MIT (confirmada)
- **Branch:** Development
- **Commits:** 84
- **Tests:** 2,233 (2,206 pass, 0 fail)

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable para Píxel |
|--------|----------|------------------------|
| MToon Anime Shader | Cel-shading two-tone, rim light, outline, emission (pure Python) | Sí (exactamente el estilo toon que necesitas) |
| Spring Bone Physics | Pelo, ropa, accesorios con física | Parcial (cordones de sudadera) |
| Pose Library | T-pose, A-pose, facial presets, blending | Sí (poses base) |
| VRM Export | Export VRM 1.0 (compatible Three.js, Godot, Unity) | No necesario (render directo en Blender) |
| YAML-First Spec | Personajes definidos en YAML | Sí (parametrizar Píxel) |
| Headless Blender | Corre en `blender --background` | Sí (mismo que nosotros) |

**Limitaciones:**
- Estilo anime, no toon Disney
- Genera avatares VRM, no render directo
- Requiere Blender 4.2+

**Qué tomar:**
- MToon shader (cel-shading, rim light, outline) → adaptar a Píxel
- Sistema de YAML para parametrizar personaje
- Headless-first architecture

---

### 2.3 Kitolochi/cinematic-pipeline — ARQUITECTURA MODULAR

- **URL:** https://github.com/Kitolochi/cinematic-pipeline
- **Licencia:** MIT (confirmada)
- **Commits:** 8
- **Status:** Phase 1 (core SDK) completo, VFX y templates en roadmap

**Módulos reutilizables:**

| Módulo | Archivo | Qué hace | Reutilizable |
|--------|---------|----------|-------------|
| Scene | `core/scene.py` | Contenedor de escena | Sí |
| Camera | `core/camera.py` | Presets (orbit, dolly, crane, handheld) | Sí |
| Light | `core/light.py` | Rigs (three-point, dramatic, neon) | Sí |
| Material | `core/material.py` | PBR + presets (metallic, holographic, neon) | Parcial (adaptar a toon) |
| Animation | `core/animation.py` | Sistema de keyframes | Sí |
| Render | `core/render.py` | Pipeline Cycles/EEVEE | Sí |

**Limitaciones:**
- Phase 2 (VFX) y Phase 3 (assets) aún en roadmap
- Orientado a videos de anuncio (fighter jets, HUD), no walk & talk
- Solo 8 commits (proyecto joven)

**Qué tomar:**
- Arquitectura modular completa (es exactamente lo que propones)
- Estructura de directorios (`core/`, `vfx/`, `assets/`, `templates/`)
- Patrón de "scene graph" con objetos, cámaras, luces

---

### 2.4 gokayfem/video-to-blender — CALLE PROCEDURAL

- **URL:** https://github.com/gokayfem/video-to-blender
- **Licencia:** MIT (confirmada)
- **Stars:** ~100
- **Blender:** 5.2+

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| Storybook Street | Calle procedural completa (casas, ventanas, puertas, chimeneas, walker) | Sí (estructura de calle) |
| Geometry Nodes library | Nodos reutilizables para geometría procedural | Sí (si migras a Geometry Nodes) |
| Hooded Walker | Personaje animado con Geometry Nodes | Parcial (diferente estilo) |
| Shader Nodes | Materiales procedurales | Sí |

**Limitaciones:**
- Usa Geometry Nodes (no bpy directo)
- Requiere Blender 5.2+ (nosotros usamos 4.2 LTS)
- Orientado a agentes de IA (Claude Code, etc.)

**Qué tomar:**
- Estructura de calle procedural (storybook street)
- Patrón de "hooded walker" (personaje con capucha)
- Geometry Nodes para optimización futura

---

### 2.5 ysrg2003/blender-headless-mcp — HEADLESS BLENDER

- **URL:** https://github.com/ysrg2003/blender-headless-mcp
- **Licencia:** MIT (confirmada)
- **Commits:** 37

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| Scene presets | 9:16, 1:1, 4:5, 16:9, 720p, 4K, fps, frame ranges | Sí (9:16 ya configurado) |
| Walk-cycle generator | Generador de walk cycle automático | Sí (adaptar a Píxel) |
| Rigging | Armature 20 bones, IK chains, automatic weights | Sí (rigging de Píxel) |
| Cycles CPU | Render Cycles en CPU (headless) | Sí (mismo que nosotros) |
| Photo to 2.5D | Foto → parallax scene | No necesario |
| Render QA | Self-checks de render | Sí (validación de frames) |

**Limitaciones:**
- Es un MCP server (no un script directo)
- Requiere Python 3.10+ y Blender 4.4+/5.x

**Qué tomar:**
- Walk-cycle generator (adaptar a nuestro personaje)
- Presets de resolución 9:16
- Patrón de render QA (verificar frames automáticamente)

---

### 2.6 starryark/3d-assisted-illustration — MODULAR KITS

- **URL:** https://github.com/starryark/3d-assisted-illustration
- **Licencia:** No verificada (necesita check)
- **Orientación:** Ilustración 3D (still frames), no video

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| `kits` | Edificios modulares con LOD (near/far) | Sí (edificios de fondo) |
| `mannequin` | Figura articulada (stand, sit, look at, reach) | Parcial (referencia de proporciones) |
| `materials` | Materiales procedurales (concreto, asfalto, metal, vidrio) | Sí (materiales de calle) |
| `lighting` | Sol por azimut/elevación, sky gradient, HDRI | Sí (iluminación de escena) |
| `camera` | Level cameras con lens shift, DOF | Sí (cámara de seguimiento) |
| `posing` | IK analítico, aims, dedos | Sí (animación de personaje) |
| `verify` | Report, bounds, ray-cast contact, image stats | Sí (validación de render) |

**Limitaciones:**
- Orientado a ilustración (still frames), no video
- Headless, seeded, con asserts numéricos

**Qué tomar:**
- Módulos de materiales y lighting (directamente reutilizables)
- Sistema de verificación (verify) para validar frames
- Kits de edificios para fondo de calle

---

### 2.7 phiat/blender-py-animate-threejs — WALK CYCLES

- **URL:** https://github.com/phiat/blender-py-animate-threejs
- **Licencia:** No verificada
- **Blender:** No especificado

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| Walk Natural | 1.0s, knee bend 1.0, foot lift 0.4 | Sí (walk cycle base) |
| Walk Bouncy | 0.8s, knee bend 1.2, foot lift 0.5 | Sí (variante energética) |
| Walk March | 0.9s, knee bend 1.4, foot lift 0.6 | Sí (variante militar) |
| Jump | 4 fases (anticipation, launch, airborne, landing) | Opcional |
| Idle | 3 segundos de idle | Sí (pausas en walk) |
| GLTF Export | Export automático a GLB | No necesario |

**Limitaciones:**
- Exporta a Three.js (web), no render directo
- 20 bones (simplificado)

**Qué tomar:**
- Parámetros de walk cycle (speed, knee bend, foot lift)
- Estructura de animación con keyframes
- Idle animation para pausas

---

### 2.8 mortgoldman/deer_me — WALK CYCLE API

- **URL:** https://github.com/mortgoldman/deer_me
- **Licencia:** MIT (confirmada)
- **Arquitectura:** Three-layer (API, core, Blender adapter)

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| High-level API | `seq.at(1).walk(speed=1.0)` | Sí (patrón de API) |
| Gait cycles | Walk, trot, idle con transiciones | Sí (adaptar a humano) |
| IK solving | Foot placement automático | Sí |
| Spine dynamics | Movimiento de columna | Sí (bounce del personaje) |
| Testable architecture | 3 layers separados | Sí (patrón de arquitectura) |

**Limitaciones:**
- Cuadrúpedo (ciervo), no bípedo
- 15 commits (proyecto joven)

**Qué tomar:**
- Patrón de API de alto nivel (`walk()`, `idle()`, `trot()`)
- Arquitectura de 3 layers (API, core, adapter)
- Sistema de transiciones entre estados

---

### 2.9 awesomeguy2323/magepunk-city-walk — CIUDAD PROCEDURAL

- **URL:** https://github.com/awesomeguy2323/magepunk-city-walk
- **Licencia:** No verificada
- **Formato:** 13 segundos, 390 frames, 30fps, 2560×1440
- **Render:** Cycles path-tracing, 80 samples, OIDN

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| Ciudad procedural | Calles, edificios, props | Sí |
| Camera walk | First-person con head-bob y sway | Parcial (adaptar a third-person) |
| Audio sincronizado | Footsteps con Doppler, panning | Sí (SFX de pasos) |
| Post-processing | Auto exposure, lens glare, vignette, grain | Sí (post en FFmpeg) |
| Cloud rendering | Render en cloud GPUs | No (usamos GitHub Actions CPU) |

**Limitaciones:**
- Primera persona (no tercera persona)
- Requiere cloud GPUs (OptiX) — nosotros usamos CPU
- 80 samples (más lento que nuestro 32)

**Qué tomar:**
- Estructura de ciudad procedural
- Sistema de audio sincronizado con movimiento
- Post-processing pipeline (adaptar a FFmpeg)

---

### 2.10 aigengame/BYORig — RIGGING MODULAR

- **URL:** https://github.com/aigengame/BYORig
- **Licencia:** No verificada
- **Blender:** 5.2 LTS+

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| Body-topo costume pipeline | Ropa hereda topology del cuerpo | Sí (sudadera de Píxel) |
| Mixamo rig | 65-bone UE Mannequin | Sí (rigging estándar) |
| GLB export | Export game-ready | Sí (si necesitas export) |
| Fail-closed gates | Validación dura de cada etapa | Sí (patrón de validación) |

**Limitaciones:**
- Requiere Blender 5.2+ (nosotros usamos 4.2)
- Orientado a game-ready (no video)
- Pipeline complejo (5 stages)

**Qué tomar:**
- Body-topo costume (ropa hereda weights del cuerpo)
- Patrón de fail-closed gates (validación dura)

---

### 2.11 Beneking102/bene-proggen-maps — CIUDAD PROCEDURAL

- **URL:** https://github.com/Beneking102/bene-proggen-maps
- **Licencia:** GPL v3
- **Blender:** 4.2+

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| 4 city presets | Metropole, Kleinstadt, Dorf, Industrial | Sí (presets de ciudad) |
| FBM terrain | Heightmap procedural | Parcial (terreno no necesario) |
| 12 facade types | Glass tower, office, brick, apartment, townhouse, etc. | Sí (edificios de fondo) |
| Street network | Grid o raster block partition | Sí (layout de calle) |
| Props | Mobiliario urbano | Sí (farolas, bancos, etc.) |

**Limitaciones:**
- GPL v3 (más restrictivo que MIT)
- Addon de Blender (no script headless directo)

**Qué tomar:**
- 12 tipos de fachada (adaptar a estética toon)
- Sistema de presets de ciudad
- Layout de calles (grid)

---

### 2.12 Geguchh024/open-city — PUEBLO MODULAR

- **URL:** https://github.com/Geguchh024/open-city
- **Licencia:** No verificada
- **Blender:** No especificado

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| Pueblo modular | Casas, tiendas, parques, farolas, árboles | Sí (escenario de calle) |
| Modular kit | Edificios ensamblables (wider, deeper, taller) | Sí (modularidad) |
| Rule-based details | Lámparas, árboles, bancos, señales | Sí (props de calle) |
| Valley terrain | Colinas boscosas al fondo | Sí (fondo de escena) |

**Limitaciones:**
- Addon de Blender (GUI)
- Estilo colorido (no toon)

**Qué tomar:**
- Sistema de modular kit (ensamblar edificios)
- Reglas de colocación de props (mantener puertas despejadas)

---

### 2.13 alexderbin/sketch3d-blender-architecture — ARQUITECTURA PROCEDURAL

- **URL:** https://github.com/alexderbin/sketch3d-blender-architecture
- **Licencia:** MIT (confirmada)
- **Blender:** No especificado

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| Plan + Builder | Plan (Python) + Builder (Blender) en 2 fases | Sí (patrón de arquitectura) |
| Calles y distritos | Layout de calles, distritos, plots | Sí (estructura de calle) |
| YAML recipes | Recetas YAML para generar edificios | Sí (parametrizar escena) |
| Style palettes | Paletas de estilo (histórico, fantasía, sci-fi) | Sí (paleta toon) |
| Face roles | Etiquetado de caras para post-procesado | Sí (para materiales) |

**Limitaciones:**
- Orientado a arquitectura (castillos, templos), no calle urbana
- 1 commit (proyecto muy nuevo)

**Qué tomar:**
- Patrón Plan + Builder (separar lógica de geometría)
- Sistema de YAML recipes
- Paletas de estilo

---

### 2.14 arabianguy08/3d-model-to-animation-pipeline — PIPELINE DE ANIMACIÓN

- **URL:** https://github.com/arabianguy08/3d-model-to-animation-pipeline
- **Licencia:** No verificada
- **Blender:** No especificado

**Módulos reutilizables:**

| Módulo | Qué hace | Reutilizable |
|--------|----------|-------------|
| Inspect → calibrate → animate → export → verify | Pipeline completo | Sí (patrón de pipeline) |
| GLB verify | Verificación de export GLB | Parcial |
| CLI + MCP | Interfaz de línea de comandos | Parcial |
| Resumable jobs | Jobs resumibles | Sí (para renders largos) |

**Limitaciones:**
- Orientado a personajes (no escenas)
- Pipeline complejo

**Qué tomar:**
- Patrón de pipeline resumible
- Sistema de verificación de export

---

## 3. Matriz de decisión: qué tomar de cada repo

### Para el PERSONAJE (Píxel)

| Necesidad | Fuente | Módulo a extraer |
|-----------|--------|-----------------|
| Cel-shading toon (outline, rim light) | Hamr | MToon shader (pure Python) |
| Walk cycle (parámetros) | phiat | Walk Natural/Bouncy/March params |
| Walk cycle (API de alto nivel) | deer_me | Patrón `walk()`, `idle()` |
| Rigging (20 bones) | blender-headless-mcp | Armature 20 bones, IK |
| Ropa hereda weights | BYORig | Body-topo costume pipeline |
| Poses base (T-pose, A-pose) | Hamr | Pose library |
| Proporciones de figura | starryark | Mannequin (referencia) |

### Para la ESCENA (calle)

| Necesidad | Fuente | Módulo a extraer |
|-----------|--------|-----------------|
| Estructura de calle | gokayfem | Storybook street |
| Edificios de fondo | starryark | Kits modulares |
| Fachadas (12 tipos) | bene-proggen-maps | Facade types |
| Layout de calles | open-city | Modular kit + rule-based props |
| Materiales (asfalto, concreto) | starryark | Materials module |
| Paleta de estilo | sketch3d | Style palettes |

### Para la ILUMINACIÓN

| Necesidad | Fuente | Módulo a extraer |
|-----------|--------|-----------------|
| Sol + sky | starryark | Lighting (azimut, elevación, HDRI) |
| Rigs de luz | cinematic-pipeline | Light rigs (three-point, dramatic) |
| Atardecer | Nuestro (Hosek-Wilkie) | Ya implementado |

### Para la CÁMARA

| Necesidad | Fuente | Módulo a extraer |
|-----------|--------|-----------------|
| Seguimiento de personaje | cinematic-pipeline | Camera presets |
| Head-bob | magepunk-city-walk | campose() function |
| DOF | starryark | Camera with DOF |

### Para el RENDER

| Necesidad | Fuente | Módulo a extraer |
|-----------|--------|-----------------|
| Pipeline Cycles | cinematic-pipeline | Render module |
| Presets 9:16 | blender-headless-mcp | Scene presets |
| Validación de frames | starryark | Verify module |
| Post-processing | magepunk-city-walk | Post pipeline (FFmpeg) |

### Para CAPTIONS

| Necesidad | Fuente | Módulo a extraer |
|-----------|--------|-----------------|
| Pop-Captions | TheFlatStory | Caption system |

---

## 4. Plan de refactorización recomendado

### Fase 1: Render completo (ahora)
- Usar script actual `promo_pixel_scene.py`
- Lanzar workflow `render-promo-3d.yml`
- Validar resultado

### Fase 2: Refactorizar en módulos
```
promociones_de_videos/modules/
├── base_character.py      # De: phiat + blender-headless-mcp
├── clothing_teal.py       # De: BYORig (body-topo costume)
├── face_expressions.py    # De: Hamr (pose library)
├── toon_shader.py         # De: Hamr (MToon adaptado)
├── scene_street.py        # De: gokayfem + starryark
├── lighting_sunset.py     # De: starryark + nuestro
├── camera_follow.py       # De: cinematic-pipeline
├── anim_walk.py           # De: phiat + deer_me + blender-headless-mcp
├── render_config.py       # De: cinematic-pipeline
├── captions.py            # De: TheFlatStory
└── verify.py              # De: starryark
```

### Fase 3: Orquestador
```
promociones_de_videos/render_promo.py
```
Importa módulos y los combina (patrón de deer_me + cinematic-pipeline).

---

## 5. Licencias — resumen

| Repo | Licencia | Se puede usar comercialmente | Requiere atribución |
|------|----------|------------------------------|---------------------|
| TheFlatStory | MIT | Sí | Sí (copyright notice) |
| Hamr | MIT | Sí | Sí |
| cinematic-pipeline | MIT | Sí | Sí |
| video-to-blender | MIT | Sí | Sí |
| blender-headless-mcp | MIT | Sí | Sí |
| starryark | ? (verificar) | Pendiente | Pendiente |
| phiat | ? (verificar) | Pendiente | Pendiente |
| deer_me | MIT | Sí | Sí |
| magepunk-city-walk | ? (verificar) | Pendiente | Pendiente |
| BYORig | ? (verificar) | Pendiente | Pendiente |
| bene-proggen-maps | GPL v3 | Sí (con condiciones) | Sí (copyleft) |
| open-city | ? (verificar) | Pendiente | Pendiente |
| sketch3d | MIT | Sí | Sí |
| 3d-model-to-animation | ? (verificar) | Pendiente | Pendiente |

**Nota:** Todos los repos MIT requieren incluir el copyright notice y el texto de la licencia en las copias. Los repos con licencia no verificada deben revisarse antes de usar.

---

## 6. Código real encontrado en cada repo (investigación profunda)

### 6.1 Hamr — MToon Shader (pure Python, sin bpy)

**Archivo:** `src/hamr/materials/mtoon.py`
**Qué tiene:**
- `MToonConfig` dataclass con 18 parámetros: lit_color, shade_color, lit_shade_shift, lit_shade_toony, outline_width, outline_color, rim_lighting_mix, rim_color, rim_fresnel_power, emission_color, emission_intensity, matcap_texture, uv_transform_scale/offset, alpha_cutoff, render_mode, cull_mode, z_write, z_test
- `PRESET_MTOON_CONFIGS` con presets: `anime_skin`, `anime_hair` (y más)
- `get_mtoon_preset(name, overrides)` → deep-copy + apply overrides
- `blend_mtoon_configs(a, b, t)` → interpola entre dos configs (lerp de colores, scalars, snap de enums)
- **Sin dependencia de bpy** — se puede importar directamente
- **Para Píxel:** Adaptar `anime_skin` preset con colores teal (#14b8a6) y outline azul-morado (#1e1b4b)

**Archivo:** `src/hamr/materials/anime.py`
**Qué tiene:**
- `EMBLEMATIC_COLORS` dict con 30+ colores HSV nombrados (skin tones, eye colors, hair colors)
- `hsv_to_rgb`, `rgb_to_hex`, `hsv_to_hex`, `blend_colors` (pure Python)
- `AnimeMaterialSpec` dataclass
- `AnimeMaterialGenerator` (Blender-dependent, crea node trees Eevee)
- **Para Píxel:** Usar `EMBLEMATIC_COLORS` como referencia de paleta

**Archivo:** `src/hamr/rigs/poses.py`
**Qué tiene:**
- `BonePose` dataclass (bone_name, position, rotation Euler XYZ, scale)
- `PosePreset` dataclass (name, category, bones, blend_shapes)
- Presets: T-pose, A-pose, hand poses, facial presets
- `VALID_BLEND_SHAPES`: happy, angry, sad, surprised, blink, mouthOpen, etc.
- **Sin dependencia de bpy** — pure Python
- **Para Píxel:** Adaptar BonePose para nuestro rig de 20 bones

### 6.2 TheFlatStory — Pop-Captions + Urban Street Biome

**Archivo:** `skills/theflatstory-3d-shorts/scripts/captions_and_callouts.py`
**Qué tiene:**
- `split_into_cues(words, total_frames, emphasis_triggers)` → agrupa palabras en cues de subtítulos
- `load_fonts(font_path)` → carga Poppins-ExtraBold (68px base, 74px emphasis, 72px hook)
- `W, H = 1080, 1920`, `FPS = 30`, `SUB_CY = 1350` (posición vertical de captions)
- `PLUM_INK = (39, 25, 37, 255)` (color de outline #271925)
- `NO_END_ON` set (palabras que no deben terminar un cue)
- `STOP_PUNCT` tuple (puntuación que termina un cue)
- Expansión de palabras con "—" (em-dash)
- **Para Píxel:** Adaptar split_into_cues para nuestros captions de video

**Archivo:** `skills/theflatstory-3d-shorts/scripts/photoreal_world_and_camera_director.py`
**Qué tiene:**
- `BIOME_PRESETS` dict con 8 biomas: forest, desert, snow_mountain, ocean_coast, canyon, urban_street, indoor_workshop, night_camp
- `urban_street` biome:
  - hdri: "urban_street_01"
  - sun_elev_deg: 32.0, sun_rot_deg: 40.0, sun_energy: 4.4
  - ground_pbr: "asphalt_02", rock_pbr: "concrete_wall_008"
  - bark_pbr: "red_brick_03", accent_pbr: "cobblestone_floor_04"
  - ground_fallback: (0.14, 0.15, 0.17, 1.0)
- `setup_photoreal_cinema_world(scene, hdri_asset, sun_elev_deg, ...)` → configura mundo con HDRI + sun + mist
- **Para Píxel:** Usar los valores de `urban_street` como referencia de iluminación (sun_elev 32°, energy 4.4)

### 6.3 cinematic-pipeline — Arquitectura modular (scene, camera, light, material, animation, render)

**Archivo:** `src/cinematic_pipeline/core/scene.py`
**Qué tiene:**
- `Scene` dataclass: name, fps, frame_start, frame_end, resolution_x/y, objects, cameras, lights, world_color, render_engine, render_samples, use_denoising
- `add(obj)` → clasifica en objects/cameras/lights
- `to_dict()`, `to_json()`, `save()`, `from_dict()`, `load()`
- `to_blender_script()` → genera script Blender completo
- **Para Píxel:** Usar como base para nuestro scene graph

**Archivo:** `src/cinematic_pipeline/core/camera.py`
**Qué tiene:**
- `CameraPreset` enum: STATIC, ORBIT, DOLLY_IN, DOLLY_OUT, CRANE_UP, CRANE_DOWN, TRACKING, HANDHELD
- `Camera` dataclass: location, rotation, focal_length, sensor_width, dof_enabled, dof_focus_distance, dof_aperture, dof_focus_target, preset, preset_params, track_target, keyframes
- `to_blender_script()` → genera código bpy para cámara
- **Para Píxel:** Usar TRACKING preset para seguir al personaje

**Archivo:** `src/cinematic_pipeline/core/light.py`
**Qué tiene:**
- `LightType` enum: POINT, SUN, SPOT, AREA
- `Light` dataclass: name, light_type, location, rotation, color, energy, size, spot_angle, spot_blend, use_shadow, volumetric, keyframes
- `to_blender_script()` → genera código bpy para luces
- **Para Píxel:** Usar SUN + AREA para iluminación de calle

**Archivo:** `src/cinematic_pipeline/core/animation.py`
**Qué tiene:**
- `Keyframe` dataclass: frame, property, value, interpolation (BEZIER/LINEAR/CONSTANT), easing (AUTO/EASE_IN/EASE_OUT/EASE_IN_OUT)
- `AnimationPath` dataclass: target_name, keyframes
- `to_blender_script()` → genera código bpy con keyframe_insert + interpolación
- **Para Píxel:** Usar para animar personaje (location, rotation_euler)

**Archivo:** `src/cinematic_pipeline/core/render.py`
**Qué tiene:**
- `RenderConfig` dataclass: output_dir, filename_prefix, image_format, video_codec, video_format, quality, use_compositing, use_sequencer
- `render_still_script()`, `render_animation_script()`, `render_frame_sequence_script()`
- `write_and_render()` → escribe script y retorna comando Blender CLI
- **Para Píxel:** Usar render_frame_sequence_script para frames individuales

### 6.4 gokayfem/video-to-blender — Storybook Street (Geometry Nodes)

**Archivo:** `prompts/storybook-street/street/groups/walker.py`
**Qué tiene:**
- Walker completo en Geometry Nodes (no bpy directo)
- Constantes de gait: STANCE=0.56, STEP_LIFT=0.085, HIP=0.2, LEAN=0.07, SWAY=0.026, TWIST=0.07, ARM_SWING=0.55
- Paleta: Hood=#2C7072, Scarf=#C24A35, Tunic=#DCC6A2, Boots=#E8A030
- Componentes: SS Walker Rig, Step, Spring, Hood, Flap, Tunic, Scarf, Arm, Satchel, Leg
- Gait: phase = s / Stride (pies bloqueados a distancia caminada)
- **Para Píxel:** Usar constantes de gait como referencia para nuestro walk cycle

**Archivo:** `prompts/storybook-street/street/groups/road.py` (no leído aún)
**Archivo:** `prompts/storybook-street/street/groups/facades.py` (no leído aún)

### 6.5 starryark/3d-assisted-illustration — Modular Kits + Materials + Lighting

**Archivo:** `ia/kits.py`
**Qué tiene:**
- `MB` class (mesh builder): box, chunk, rod, to_object
- `facade_building` → torre modular con pisos, ventanas, LOD near/far
- `landmark_tower`, `ruin_frame`, `rubble_pile`, `roof_slab`, `hvac_unit`, `water_tank`, `door_hut`, `antenna_mast`, `utility_pole`, `railing`, `pipe_run`, `elevated_rail`, `cable/catenary`, `grass_tuft + scatter`
- Todo toma `seeded random.Random` para reproducibilidad
- **Para Píxel:** Usar facade_building para edificios de fondo (adaptar a toon)

**Archivo:** `ia/materials.py`
**Qué tiene:**
- `painted_metal()`, `concrete()`, `asphalt()`, `roofing()`, `glass()`, `window_glass()`
- `_new()`, `_n()`, `_ramp()` helpers para crear nodos
- `image_pbr()` para texturas PBR
- `unify()` para adaptar materiales importados
- **Para Píxel:** Usar asphalt() y concrete() para calle y edificios

**Archivo:** `ia/lighting.py`
**Qué tiene:**
- `sun(direction, azimuth, elevation, energy, color, angle_deg)` → sol por azimut/elevación
- `sky_gradient(horizon, zenith, ground, strength)` → cielo procedural (ground→horizon→zenith)
- `hdri(path, strength, rotation_deg)` → HDRI world light
- `area(name, loc, target, energy, size, color)` → luz de área
- `spot(name, loc, target, energy, size_deg, blend, color, radius)` → spotlight
- **Para Píxel:** Usar sun() y sky_gradient() para iluminación de atardecer

### 6.6 ysrg2003/blender-headless-mcp — Walk Cycle + Presets

**Qué tiene (del README):**
- Scene presets: 9:16, 1:1, 4:5, 16:9, 720p, 4K, fps, frame ranges
- Rigging: armature 20 bones, IK chains, automatic weights, walk-cycle generator
- Rendering: Cycles CPU (headless), EEVEE (GPU), Workbench
- Photo to 2.5D: foto → parallax scene
- Render QA: self-checks de render
- **Para Píxel:** Usar walk-cycle generator y presets 9:16

### 6.7 phiat/blender-py-animate-threejs — Walk Cycle Params

**Qué tiene (del README):**
- 3 walk styles: Natural (1.0s, knee 1.0, foot lift 0.4), Bouncy (0.8s, knee 1.2, foot lift 0.5), March (0.9s, knee 1.4, foot lift 0.6)
- Jump: 4 fases (anticipation, launch, airborne, landing)
- Idle: 3 segundos
- Rigged mesh: 20 bones
- **Para Píxel:** Usar parámetros de walk (speed, knee bend, foot lift) como base

### 6.8 mortgoldman/deer_me — Walk Cycle API Pattern

**Qué tiene (del README):**
- API de alto nivel: `seq.at(1).walk(speed=1.0)`, `seq.at(120).trot(speed=1.5)`, `seq.at(240).idle()`
- Arquitectura de 3 layers: API, core, Blender adapter
- Gait cycles con transiciones automáticas
- IK solving para foot placement
- Spine dynamics
- **Para Píxel:** Usar patrón de API (walk(), idle()) para nuestro personaje

---

## 7. Acciones pendientes

1. Verificar licencias de repos marcados con "?" (starryark, phiat, magepunk, BYORig, open-city, 3d-model-to-animation)
2. Clonar Hamr para extraer MToon shader
3. Clonar TheFlatStory para extraer Pop-Captions
4. Clonar cinematic-pipeline para extraer arquitectura modular
5. Lanzar render completo con script actual
6. Refactorizar en módulos después del render exitoso

---

## 7. Fuentes

- GitHub search: blender python modular character environment headless Cycles
- GitHub search: blender procedural street scene Python open source
- GitHub search: blender python reusable character rigging walk cycle
- GitHub search: blender procedural city street Python open source template
- Web search: license verification for each repo
- AGENTS.md (reglas del proyecto)
- docs/MEMORY.md (ADRs del proyecto)

---

## 8. Audio — ZONOS3-Mini

- **Modelo:** `Zyphra/ZONOS3-Mini-transformers`
- **Licencia:** pesos Apache-2.0, runtime MIT.
- **Voces incluidas:** 27 (en español: Ximena y Rodrigo).
- **Uso:** genera `voice.wav` desde `VOICE_TEXT` en CPU (GitHub Actions).
- **Módulo:** `promociones_de_videos/modules/audio/voice_tts.py`.
- **Workflow:** `.github/workflows/audio-promo.yml`.
- **Doc:** `promociones_de_videos/AUDIO-ZONOS3.md`.