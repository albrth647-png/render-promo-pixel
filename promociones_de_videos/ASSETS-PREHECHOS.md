# Assets Pre-Hechos (Pre-made) — Modelos 3D, Animaciones y Entornos

> Fecha: Diciembre 2026
> Objetivo: Catálogo de assets 3D pre-hechos (modelos, animaciones, entornos) con licencias CC0/free que se pueden descargar y reutilizar directamente en Blender para renderizar con toon shader. No es necesario modelar desde cero.

---

## 1. Resumen ejecutivo

Se encontraron **3 categorías** de assets pre-hechos que se pueden descargar y usar directamente:

| Categoría | Cantidad | Licencia | Formato | Uso |
|-----------|----------|----------|---------|-----|
| Personajes 3D (toon/anime) | 132+ modelos | CC0 | GLB | Importar en Blender, aplicar toon shader |
| Personajes riggeados con animaciones | 8+ personajes | CC0 | GLB/FBX | Walk, idle, run, jump ya animados |
| Animaciones sueltas (walk cycles) | 1,249+ clips | CC0/CC BY | GLB/FBX/BVH | Aplicar a nuestro personaje |
| Entornos urbanos (calles, edificios) | 373+ modelos | CC0 | GLB/FBX/OBJ/BLEND | Importar como fondo de escena |
| Calles modulares (tiles) | 90+ assets | CC0 | FBX/OBJ/Blend | Ensamblar calle procedural |
| Props urbanos (farolas, bancos, etc.) | 167+ modelos | CC0 | GLB | Decorar escena |

**Ventaja clave:** Con estos assets, no necesitas modelar nada. Solo importas, aplicas toon shader y renderizas.

---

## 2. PERSONAJES 3D PRE-HECHOS

### 2.1 mint.gg — 132 Anime/Chibi Characters (CC0)

- **URL:** https://mint.gg/free-3d-models/collection/anime-and-chibi-characters
- **Licencia:** CC0 1.0 (dominio público, uso comercial sin atribución)
- **Formato:** GLB (con texturas embebidas)
- **Tris:** 18,302–20,000 por modelo
- **Tamaño:** ~1.4–1.6 MB por modelo
- **Descarga:** Sin registro, sin cuenta

**Modelos relevantes para Píxel:**

| Modelo | Tris | Tamaño | URL directa |
|--------|------|--------|-------------|
| Cel Shaded Anime Girl | 18,944 | 1.4 MB | https://mint.gg/free-3d-models/cel-shaded-anime-girl |
| Toon Girl Character | 19,886 | 1.5 MB | https://mint.gg/free-3d-models/toon-girl-character |
| Chibi Adventurer Character | 18,582 | 1.4 MB | https://mint.gg/free-3d-models/chibi-adventurer-character |
| Stylized Wizard Character | 19,894 | 1.4 MB | https://mint.gg/free-3d-models/stylized-wizard-character |
| VTuber Style Anime Boy | ~19,000 | ~1.5 MB | https://mint.gg/free-3d-models/vtuber-style-anime-boy |

**Cómo usar:**
1. Descargar GLB
2. Importar en Blender (`bpy.ops.import_scene.gltf()`)
3. Aplicar MToon shader (de Hamr) o toon shader propio
4. Renderizar con Cycles

**Limitación:** Son modelos estáticos (sin rig/animación). Necesitan rigging para animar.

---

### 2.2 Vuena/free-low-poly-characters-cc0 — 8 Personajes Riggeados (CC0, GitHub)

- **URL:** https://github.com/Vuena/free-low-poly-characters-cc0
- **Licencia:** CC0 (dominio público, sin atribución)
- **Formato:** GLB + FBX + texturas
- **Rig:** 22 huesos, Mixamo-compatible
- **Tris:** 2,466–4,628 por personaje
- **Animaciones:** 10 por personaje (idle, walk, run, jump, fall, wave, cheer, dance, punch, death)
- **FPS:** 30 fps, en place (sin root motion)

**Personajes disponibles:**
- Hero, Knight, Wizard, Astronaut, Pirate, Robot, Zombie, Princess

**Cómo usar:**
1. Clonar repo o descargar GLB
2. Importar en Blender
3. Las animaciones ya vienen incluidas en el GLB
4. Aplicar toon shader
5. Renderizar

**Ventaja:** Ya tienen walk cycle animado. Solo importar y renderizar.

---

### 2.3 Quaternius Universal Animation Library — 120+ Animaciones (CC0)

- **URL:** https://quaternius.itch.io/universal-animation-library
- **Licencia:** CC0 (dominio público)
- **Formato:** .BLEND (con rig y animaciones) + FBX/GLB exportados
- **Animaciones:** 120+ (locomoción 8 direcciones, jog, sprint, push, crawling, swimming, sitting, death, emotes, combate)
- **Rig:** Universal humanoid (compatible con Mixamo, Unreal, Godot, Unity)
- **Root motion:** Dos versiones (con y sin root motion)

**Cómo usar:**
1. Descargar .BLEND
2. Importar animaciones en Blender
3. Retargetear a nuestro personaje (si es necesario)
4. Renderizar

---

### 2.4 Vinish.dev — 36 Animaciones (CC0)

- **URL:** https://vinish.dev/free-3d-models/character-animations
- **Licencia:** CC0
- **Formato:** GLB (con todas las animaciones embebidas)
- **Animaciones:** 36 clips (locomoción, gestos, combate, fitness, sitting, dance)
- **Rig:** 65 huesos, Mixamo bone names (mixamorig:Hips, Spine, etc.)
- **Tamaño:** ~3.2 MB por personaje (man + woman)

**Cómo usar:**
1. Descargar GLB (man o woman)
2. Importar en Blender
3. Todas las animaciones ya están dentro del GLB
4. Aplicar toon shader
5. Renderizar

---

### 2.5 KinemIQ — 460 Animaciones (CC0/CC BY)

- **URL:** https://kinemiq.app/free-game-animations
- **Licencia:** 175 CC0 + 170 CC BY 4.0 + 115 CC BY 3.0
- **Formato:** FBX, GLB, BVH
- **Animaciones:** 460 clips (walks, runs, idles, punches, kicks, sword moves, blocks, dodges, jumps)
- **Rig:** Humanoid estándar (Mixamo-compatible)
- **Preview:** En navegador, sin descarga

**Cómo usar:**
1. Preview en navegador
2. Descargar clips individuales en FBX/GLB/BVH
3. Importar en Blender
4. Aplicar a nuestro personaje

---

### 2.6 SupaVoxel — 160 Animaciones (CC0)

- **URL:** https://supavoxel.com/animation-library
- **Licencia:** CC0
- **Formato:** GLB
- **Animaciones:** 160 clips (walks, runs, idles, sword combos, dances, everyday actions)
- **Rig:** Soporta Mixamo, Mesh2Motion, Unreal, VRoid, Character Creator, Unity

---

### 2.7 Marrow — 1,249 Animaciones (GLB)

- **URL:** https://marrowrig.com/animations
- **Licencia:** Free (verificar términos)
- **Formato:** GLB
- **Animaciones:** 1,249 clips (walks, runs, idles, dances, fighting, etc.)
- **Categorías:** Walk and run (348), Idle (46), Dance (53), Fighting (59), y más

---

### 2.8 RancidMilk — 2,000+ Animaciones (CMU Mocap)

- **URL:** https://rancidmilk.itch.io/free-character-animations
- **Licencia:** CMU Mocap (uso comercial permitido, no revender datos directamente)
- **Formato:** Blender file + FBX + glTF
- **Animaciones:** 2,000+ (mocap real)
- **Tamaño:** 958 MB (Blender), 764 MB (glTF), 441 MB (FBX)

---

## 3. ENTORNOS URBANOS PRE-HECHOS

### 3.1 Kenney City Kit (Roads) — 90 Assets (CC0)

- **URL:** https://kenney.nl/assets/city-kit-roads
- **Licencia:** CC0
- **Formato:** FBX, OBJ, Blend
- **Assets:** 90 (roads, intersections, props)
- **Actualizado:** Octubre 2026

**Cómo usar:**
1. Descargar pack
2. Importar en Blender
3. Ensamblar calle modular
4. Aplicar materiales toon

---

### 3.2 Quaternius Modular Streets Pack — 25 Assets (CC0)

- **URL:** https://quaternius.com/packs/modularstreets.html
- **Licencia:** CC0
- **Formato:** FBX, OBJ, Blend
- **Assets:** 25 (modular roads, sidewalks, etc.)
- **Actualizado:** Marzo 2018

---

### 3.3 Vinish.dev City Kit — 10 Modelos (CC BY 4.0)

- **URL:** https://vinish.dev/free-3d-models/city-kit
- **Licencia:** CC BY 4.0 (requiere atribución)
- **Formato:** GLB
- **Modelos:** 10 (road straight, crossroads, street light, traffic signal, fire hydrant, 2 brick apartment blocks)
- **Escala:** 16 m por tile

---

### 3.4 Mint.gg Urban Street — 167 Modelos (CC0)

- **URL:** https://mint.gg/free-3d-models/collection/urban-street-and-city-assets
- **Licencia:** CC0
- **Formato:** GLB (FBX/OBJ/STL/USDZ)
- **Modelos:** 167 (city blocks, traffic signals, buses, taxis, benches, streetlights, kiosks, vending machines, sidewalks)
- **Tris:** 104–20,000 por modelo

---

### 3.5 Mint.gg Street Scenes — 19 Escenas Completas (CC0)

- **URL:** https://mint.gg/free-3d-models/collection/street-scenes
- **Licencia:** CC0
- **Formato:** GLB
- **Escenas:** 19 (city streets, back alleys, bazaars, night markets, town squares, dioramas de París, Londres, Estambul, calles japonesas, indias, árabes)
- **Tris:** 154–19,962 por escena

**Ventaja:** Escenas completas listas para usar como fondo. Solo importar y renderizar.

---

### 3.6 Grab3D City Builder Pack — 373 Modelos (CC0)

- **URL:** https://grab3d.com/packs/city-builder-pack/
- **Licencia:** CC0
- **Formato:** GLB, FBX, BLEND, USDZ, OBJ
- **Modelos:** 373 (11 kits: buildings, roads, vehicles, police, subway, bank, shops, gas station, villagers)
- **Kits incluidos:**
  - Cozy Buildings Kit (60 modelos)
  - Urban Street Kit (36 modelos)
  - Cozy Vehicles Kit
  - Cozy Retro Cars Kit
  - Cozy Police & Emergency Services Kit
  - Cozy Subway & Metro Kit
  - Cozy Bank & Heist Kit
  - Cozy Retro Shops Kit
  - Cozy Gas Station & Roadside Kit
  - Cozy Villagers Kit

---

### 3.7 kayquer/kit-cidade-lowpoly — 207 Modelos (CC0, GitHub)

- **URL:** https://github.com/kayquer/kit-cidade-lowpoly
- **Licencia:** CC0
- **Formato:** glTF/GLB
- **Modelos:** 207 (casas, tiendas, transporte, granjas, carreteras modulares, terreno, vehículos, mobiliario urbano, árboles brasileños)
- **Tris:** Máximo 1,500 por modelo
- **Colores:** Planos (sin texturas)
- **Idiomas:** Inglés, Portugués, Español

---

### 3.8 KayKit City Builder Bits — 32+ Modelos (CC0)

- **URL:** https://kaylousberg.itch.io/city-builder-bits
- **Licencia:** CC0
- **Formato:** OBJ, FBX, GLTF
- **Modelos:** 32+ (ciudades, edificios, props)
- **Textura:** Single gradient atlas (1024x1024)

---

## 4. MATRIZ DE DECISIÓN: Qué asset usar para qué

### Personaje (Píxel)

| Necesidad | Asset recomendado | Fuente | Licencia |
|-----------|-------------------|--------|----------|
| Personaje toon pre-hecho | Cel Shaded Anime Girl | mint.gg | CC0 |
| Personaje toon pre-hecho | Toon Girl Character | mint.gg | CC0 |
| Personaje riggeado con walk | Hero/Knight/Wizard/etc. | Vuena (GitHub) | CC0 |
| Walk cycle animado | 10 anims incluidas | Vuena (GitHub) | CC0 |
| Walk cycle (más variedad) | 120+ anims | Quaternius | CC0 |
| Walk cycle (más variedad) | 460 anims | KinemIQ | CC0/CC BY |
| Walk cycle (más variedad) | 1,249 anims | Marrow | Free |
| Walk cycle (mocap real) | 2,000+ anims | RancidMilk | CMU |

### Escena (calle)

| Necesidad | Asset recomendado | Fuente | Licencia |
|-----------|-------------------|--------|----------|
| Escena completa de calle | City Street Diorama | mint.gg | CC0 |
| Escena completa de calle | European Town Square | mint.gg | CC0 |
| Escena completa de calle | City Back Alley | mint.gg | CC0 |
| Tiles de carretera | City Kit (Roads) | Kenney | CC0 |
| Tiles de carretera | Modular Streets Pack | Quaternius | CC0 |
| Edificios de fondo | Cozy Buildings Kit | Grab3D | CC0 |
| Edificios de fondo | kit-cidade-lowpoly | GitHub | CC0 |
| Props urbanos (farolas, bancos) | Urban Street Kit | Grab3D | CC0 |
| Props urbanos | Urban Street collection | mint.gg | CC0 |
| Escena modular completa | City Builder Pack | Grab3D | CC0 |

---

## 5. Plan de acción recomendado

### Opción A: Usar assets pre-hechos (MÁS RÁPIDO)

1. **Descargar personaje toon** de mint.gg (Cel Shaded Anime Girl o Toon Girl Character)
2. **Descargar escena de calle** de mint.gg (City Street Diorama o City Back Alley)
3. **Descargar props** de Grab3D (Urban Street Kit)
4. **Importar todo en Blender** (`bpy.ops.import_scene.gltf()`)
5. **Aplicar MToon shader** (de Hamr) a personaje y props
6. **Renderizar con Cycles** (ya no necesitas modelar nada)

**Tiempo estimado de setup:** 1-2 horas (vs. días de modelado)

### Opción B: Usar animaciones pre-hechas + personaje propio

1. **Modelar Píxel** (como ya hicimos en promo_pixel_scene.py)
2. **Importar animaciones** de Vuena (8 personajes con 10 anims cada uno) o Quaternius (120+ anims)
3. **Retargetear** animaciones al rig de Píxel
4. **Renderizar con Cycles**

**Ventaja:** Píxel mantiene su identidad (sudadera teal, cordones naranjas)

### Opción C: Híbrido (RECOMENDADO)

1. **Usar personaje pre-hecho** de mint.gg como base (toon, CC0)
2. **Re-texturizar** con colores de Píxel (teal, naranja)
3. **Usar animaciones** de Vuena/Quaternius (walk cycle ya hecho)
4. **Usar escena de calle** de mint.gg/Grab3D (pre-hecha)
5. **Aplicar MToon shader** (de Hamr)
6. **Renderizar con Cycles**

**Ventaja:** Lo mejor de ambos mundos — personaje toon pre-hecho + animaciones pre-hechas + escena pre-hecha + toon shader propio

---

## 6. Cómo importar assets en Blender (código)

```python
import bpy
import os

# Importar GLB
bpy.ops.import_scene.gltf(filepath="/path/to/character.glb")

# Importar FBX
bpy.ops.import_scene.fbx(filepath="/path/to/character.fbx")

# Importar OBJ
bpy.ops.wm.obj_import(filepath="/path/to/scene.obj")

# Listar objetos importados
for obj in bpy.context.selected_objects:
    print(obj.name, obj.type)
```

---

## 7. Fuentes y créditos

- mint.gg — CC0 (sin atribución requerida)
- Vuena/free-low-poly-characters-cc0 — CC0 (sin atribución)
- Quaternius — CC0 (sin atribución)
- Kenney — CC0 (sin atribución)
- Grab3D — CC0 (sin atribución)
- KayKit — CC0 (sin atribución)
- Vinish.dev — CC0 (sin atribución)
- SupaVoxel — CC0 (sin atribución)
- KinemIQ — CC0/CC BY 4.0/CC BY 3.0 (verificar cada clip)
- Marrow — Free (verificar términos)
- RancidMilk — CMU Mocap (uso comercial OK, no revender datos)

**Nota:** Los assets CC0 no requieren atribución. Los CC BY requieren crédito al autor. Los CMU Mocap no se pueden revender directamente.