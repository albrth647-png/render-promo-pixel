# Packs CC0 — assets 3D congelados en el repo

> Los packs ya están en el repo (`promociones_de_videos/assets/packs/`). El workflow no descarga nada de internet en el render: el `checkout` ya los trae.

## Contenido

| Pack | Tipo | Archivo | Licencia | Fuente |
|---|---|---|---|---|
| `vuena_hero` | Personaje | `vuena/blocky_01_hero.glb` (370 KB) | CC0-1.0 | https://github.com/Vuena/free-low-poly-characters-cc0 |
| `kayquer_street` | Escena | `kayquer_street/ruas/*.glb`, `mobiliario/*.glb`, `edificios/*.glb` | CC0-1.0 | https://github.com/kayquer/kit-cidade-lowpoly |

- Vuena Hero: 2976 tris, rig de 22 huesos Mixamo-compatible, 10 clips (`idle, walk, run, jump, fall, wave, punch, death, cheer, dance`), 1.8 m, origen en pies, mira +Z. Skin rígido (look blocky), sin animación facial.
- Kayquer Street: piezas low-poly de calle (asfalto, banco, poste, semáforo, edificios), sin texturas (color por material).

## Manifest

`assets/packs/manifest.json`:

- `character`: `id`, `path`, `sha256`, `target_height_m`, `yaw_deg`, `clip`.
- `scene`: `id`, `scale`, `objects` con `path`, `sha256`, `anchor` (`bottom`/`top`), `location`, `repeat` (`axis`, `count`, `start`, `step`), `rotation_z`, `scale`.
- `sha256` se verifica al cargar; si no coincide, el loader falla (fail-closed).

## Flags de `render_promo.py`

```
--character-source procedural|pack   (default procedural)
--pack-character vuena_hero
--scene-source procedural|pack       (default procedural)
--pack-scene kayquer_street
```

Modo `pack`:

1. `load_character_pack(pack_id)`: import GLB/FBX/OBJ, valida malla/vértices/armature, normaliza altura (1.7 m), yaw (180°) y pies en z=0, aplica toon shader conservando la textura/paleta, asigna el clip y lo loopea con modificador `CYCLES`. Crea un Empty `PackRoot` para el avance +Y.
2. `setup_pack_walk(...)`: mueve `PackRoot` +Y a `WALK_SPEED` y la cámara con él.
3. `load_scene_pack(pack_id)`: importa cada pieza, la coloca con `location`/`repeat`, la ancla (top/bottom), le aplica toon shader.
4. Si el pack falta o falla: imprime WARNING y vuelve a procedural (no rompe el render).

## Workflows

- `pack-smoke.yml`: 2 frames con `--character-source pack` y `--scene-source procedural|pack`.
- `smoke-test-3d.yml` y `render-promo-3d.yml`: inputs `character_source`, `pack_character`, `scene_source`, `pack_scene`.

## Validación (23 dic 2026)

- `51366785727` pack-smoke (personaje CC0 + calle procedural): success, 6m31s.
- `51368121082` pack-smoke (personaje CC0 + calle Kayquer): success, 4m29s. Frame: héroe al centro, calle con asfalto/aceras/farolas/bancos/edificios.
- `51359307023` smoke 15 frames (procedural): success, 26m39s (~1.7 min/frame en llvmpipe).
- Desde `d9484c0`/siguiente commit: `smoke-test-3d.yml` y `render-promo-3d.yml` usan `pack` por defecto para personaje y escena, con fallback a procedural si el pack falla.

## Cómo añadir otro pack

1. Guardar el archivo en `assets/packs/<pack>/...` (con `LICENSE` y `CREDITS.md`).
2. Calcular `sha256sum archivo.glb`.
3. Añadir la entrada al `manifest.json`.
4. Probar con `pack-smoke.yml` antes de usarlo en el render completo.
