# Skills (Claude Code / Agent Skills) para Crear Videos 3D en Blender

> Fecha: Diciembre 2026
> Objetivo: Catálogo de skills de Claude Code y agentes de IA que automatizan la creación de videos 3D en Blender. Estos skills se pueden instalar y usar directamente.

---

## 1. Resumen ejecutivo

Se encontraron **8 skills** que automatizan la creación de videos 3D en Blender. Los más relevantes para tu proyecto son:

| Skill | Licencia | Qué hace | Blender | Headless |
|-------|----------|----------|---------|----------|
| chibi-realism | MIT | Chibi en mundo fotorreal, voz, SFX, subtítulos | 4.2+ | Sí |
| blender-film-making | MIT | Shorts path-traced, scored, 10-20s | 4.2+ | Sí |
| blender-director | MIT | Story → Short 20s, voz, captions | Sí | Sí |
| ai-3d-animator-skill | MIT | 3D + animación + sound design, 14 estilos | Sí | Sí |
| blender-procedural-animation | ? | Films procedurales, multi-agent QA | Sí | Sí |
| creator-generalist | ? | 3D generalist, múltiples modos | Sí | Sí |
| blender-code-film | ? | Film desde código, sin GUI | Sí | Sí |

---

## 2. Detalle por skill

### 2.1 Ayushgautam78/chibi-realism — MÁS RELEVANTE

- **URL:** https://github.com/Ayushgautam78/chibi-realism
- **Licencia:** MIT
- **Blender:** 4.2+
- **Python:** 3.10+
- **Assets:** Poly Haven CC0

**Qué hace:**
- Convierte una idea en una línea en un video narrado completo
- Personaje chibi (cabeza grande, cuerpo pequeño) con ojos húmedos, párpados, pelo, piel con poros
- Mundos fotorreal: HDRI de Poly Haven, modelos escaneados, texturas PBR
- Sets incluidos: desk room, mountain hill station, town street, forest clearing
- Narración ElevenLabs con timestamp por palabra
- SFX Foley, mezclados a -14 LUFS
- Subtítulos quemados (burned-in)
- Renderer resumible (sobrevive crashes)
- Preview gates: stills low-res → clip corto → render largo
- Dos engines: Blender (Cycles) y Web (three.js)

**Cómo usar:**
1. Clonar repo
2. Pegar link en Claude Code
3. Describir el video
4. El agente hace todo: script, sets, animación, voz, SFX, subtítulos, render

**Relevancia para Píxel:** MUY ALTA
- Personaje chibi con walk, sit, type, wave, point, shrug, nod
- Mundo fotorreal con streets
- Pipeline completo (voz, SFX, subtítulos)
- Renderer resumible
- Preview gates antes de render largo

**Limitación:** Personaje es chibi (no toon Disney). Pero se puede adaptar.

---

### 2.2 manfye/blender-film-making — CLAUDE CODE SKILL

- **URL:** https://github.com/manfye/blender-film-making
- **Licencia:** MIT
- **Blender:** 4.2+ (tested 5.3)
- **GPU:** Requiere GPU decente (tested M2 Mac mini)

**Qué hace:**
- `/start-blender-film` → entrevista de 4-5 preguntas
- Construye, renderiza, revisa, scorea y entrega MP4
- Todo generado por código: modelos, materiales, luces, cámara, música, SFX
- Cycles path-tracing
- Verificación frame por frame
- Música sintetizada (orquesta)
- FFmpeg para encode

**Skills incluidos:**
- `start-blender-film` → entrevista + producción
- `blender-film-making` → shorts de calidad cinema

**Cómo usar:**
1. `git clone https://github.com/manfye/blender-film-making.git`
2. `cd blender-film-making && claude`
3. `/start-blender-film`
4. Responder preguntas (héroe, qué pasa, dónde, cómo se siente, duración)
5. Claude hace todo

**Relevancia para Píxel:** ALTA
- Pipeline completo de producción
- Verificación frame por frame
- Música sintetizada
- Pero: genera todo desde código (no usa assets pre-hechos)

---

### 2.3 joshpocock/blender-director — CLAUDE SKILL

- **URL:** https://github.com/joshpocock/blender-director
- **Licencia:** MIT
- **Blender:** Requiere Blender

**Qué hace:**
- Una historia verdadera → Short 20s para YouTube Shorts/Reels/TikTok
- Escribe la historia con twist ending
- Verifica hechos en 2 fuentes
- Planifica un shot por línea
- Construye y anima mundo de formas simples
- Revisa sus propios renders y corrige
- Entrega MP4 vertical con voz y captions de una palabra
- SFX opcionales (--sfx)

**Cómo usar:**
1. Clonar repo
2. Usar como skill de Claude
3. Dar una historia
4. Claude hace todo

**Relevancia para Píxel:** MEDIA
- Orientado a historias reales (no promocional)
- Pero el pipeline de render + voz + captions es reutilizable

---

### 2.4 matinsizen/ai-3d-animator-skill — AI AGENT SKILL

- **URL:** https://github.com/matinsizen/ai-3d-animator-skill
- **Licencia:** MIT
- **Blender:** Sí

**Qué hace:**
- Convierte cualquier LLM en artista 3D profesional
- Three.js + Blender pipelines
- 14 estilos de arte (paletas, geometría, materiales, iluminación, motion)
- 5 modelos de ejemplo riggeados (human, cat, jet, robot, car) en ambos pipelines
- Animación con 12 principios (anticipation, squash & stretch, overlap, settle, arcs, secondary motion)
- Easing library (JS + Blender keyframes)
- Cámara cinematográfica (push-ins, orbits, chase rigs, shot grammar, DOF)
- Sound design
- QA gate
- Delivery

**Modelos de ejemplo:**
- Milo (human) — walk, idle, wave
- Puffy cat, jet fighter, mech robot, car

**Relevancia para Píxel:** ALTA
- Modelos riggeados con walk cycle
- Easing library para animación
- 14 estilos incluyendo "Puffy/Bubbly" (zero sharp edges)
- Pero: orientado a LLMs, no directamente a GitHub Actions

---

### 2.5 kishu-y/blender-procedural-animation-skill — MULTI-AGENT

- **URL:** https://github.com/kishu-y/blender-procedural-animation-skill
- **Licencia:** No verificada
- **Blender:** Sí

**Qué hace:**
- Agent skill para dirigir, animar, revisar y entregar cortos 3D en Blender
- Multi-agent: golden poses, 12 principios, manos, contactos
- Feed: character reference + voice line
- Produce: poses, animación, cámara, lip sync, critique, edición final

**Skills incluidos:**
- `procedural-blender-animation` → pilot (brief, stages, quality gates)
- `three-d-modeling` → meshes desde referencias
- `three-d-rigging` → rigs y controls
- `three-d-body-animation` → body acting (golden poses, weight, timing, overlap, locomotion)
- `three-d-hands-contacts` → manos y contactos

**Relevancia para Píxel:** ALTA
- Pipeline multi-agent completo
- Golden poses + 12 principios
- Lip sync (para voz)
- Pero: complejo (multi-agent)

---

### 2.6 remi-kailli/blender-procedural-animation-skill — FORK

- **URL:** https://github.com/remi-kailli/blender-procedural-animation-skill
- **Licencia:** No verificada
- **Blender:** Sí

**Qué hace:** Mismo que kishu-y pero con mejoras:
- Brief de 5 preguntas
- Visual quality contract
- Agent workflow con approval gates
- Effects, physics settling, mechanical motion
- Fast iteration method

**Relevancia para Píxel:** ALTA (mismo que kishu-y, con mejoras)

---

### 2.7 codepawl/creator-generalist — 3D GENERALIST

- **URL:** https://github.com/codepawl/creator-generalist
- **Licencia:** No verificada
- **Blender:** Sí

**Qué hace:**
- Múltiples modos:
  - `cutaway` → Short 60s de cutaway
  - `story` → storytelling con personaje, kitbashed set, acting
  - `world` → entorno 3D rico, diorama
  - `character` → personaje riggeado con clips retargeteados
  - `asset` → modelo hero, prop, material PBR
  - `build-up` → film de build-up (código construye escena)

**Relevancia para Píxel:** MEDIA
- Modo `story` es relevante (personaje + set + acting)
- Modo `character` para rigging
- Pero: complejo (múltiples modos)

---

### 2.8 vargHQ/skills — BLENDER CODE FILM

- **URL:** https://github.com/vargHQ/skills
- **Licencia:** No verificada
- **Blender:** Sí

**Qué hace:**
- Agent puede hacer film 3D completo sin tocar GUI de Blender
- Escribe un archivo Python que construye el mundo, coloca cámaras y renderiza frames
- Todo en código

**Relevancia para Píxel:** MEDIA
- Orientado a agentes (no directamente a GitHub Actions)
- Pero el patrón de "un archivo Python que construye todo" es lo que ya hacemos

---

## 3. Matriz de decisión: Qué skill usar para qué

| Necesidad | Skill recomendado | Por qué |
|-----------|-------------------|---------|
| Video completo (voz + SFX + subtítulos) | chibi-realism | Pipeline completo, resumible, preview gates |
| Short path-traced (10-20s) | blender-film-making | Cycles, verificación frame-by-frame, música |
| Story → Short con twist | blender-director | Escribe historia, verifica hechos, entrega MP4 |
| Animación profesional (12 principios) | ai-3d-animator-skill | 14 estilos, easing library, QA gate |
| Multi-agent QA | blender-procedural-animation | Golden poses, lip sync, contactos |
| 3D generalist (múltiples modos) | creator-generalist | cutaway, story, world, character, asset |

---

## 4. Cómo instalar un skill

```bash
# Buscar skills disponibles
npx skills find blender

# Instalar un skill
npx skills add <owner/repo> --skill <name> --yes

# Ejemplo: instalar chibi-realism
npx skills add Ayushgautam78/chibi-realism --skill chibi-realism --yes

# Ejemplo: instalar blender-film-making
npx skills add manfye/blender-film-making --skill blender-film-making --yes
```

---

## 5. Plan de acción recomendado

### Para tu video de Píxel (30s, 9:16, toon, calle):

**Opción A: Usar chibi-realism (MÁS COMPLETO)**
1. Instalar skill: `npx skills add Ayushgautam78/chibi-realism --skill chibi-realism --yes`
2. Adaptar personaje chibi → Píxel (teal, naranja, toon)
3. Adaptar mundo → calle (en vez de desk room)
4. Usar pipeline de voz (Edge TTS en vez de ElevenLabs)
5. Renderizar en GitHub Actions

**Opción B: Usar blender-film-making (MÁS SIMPLE)**
1. Instalar skill: `npx skills add manfye/blender-film-making --skill blender-film-making --yes`
2. Adaptar a toon style
3. Usar para generar shorts rápidos
4. Renderizar en GitHub Actions

**Opción C: Combinar (RECOMENDADO)**
1. Usar assets pre-hechos (mint.gg, Vuena, Grab3D) para personaje + escena
2. Usar MToon shader de Hamr para toon style
3. Usar arquitectura modular de cinematic-pipeline
4. Usar pipeline de chibi-realism para voz + SFX + subtítulos
5. Renderizar en GitHub Actions con workflow existente

---

## 6. Licencias

| Skill | Licencia | Comercial | Atribución |
|-------|----------|-----------|------------|
| chibi-realism | MIT | Sí | Sí |
| blender-film-making | MIT | Sí | Sí |
| blender-director | MIT | Sí | Sí |
| ai-3d-animator-skill | MIT | Sí | Sí |
| blender-procedural-animation | ? | Pendiente | Pendiente |
| creator-generalist | ? | Pendiente | Pendiente |
| blender-code-film | ? | Pendiente | Pendiente |
