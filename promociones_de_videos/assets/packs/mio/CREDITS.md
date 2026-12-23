# Mio — créditos y origen

- **Malla fuente**: `promociones_de_videos/mio/hy3d-model.glb` (asset del usuario, generado con Hunyuan3D; 20 002 vértices / 40 000 triángulos, sin rig, materiales ni animaciones).
- **Generación del pack**: `promociones_de_videos/tools/build_mio_pack.py` ejecutado con Blender 4.2 LTS en GitHub Actions (`.github/workflows/build-character.yml`).
- **Incluye**: rig canónico de 21 huesos (mismos nombres que `modules/character/base_character.py`), pesos suaves deterministas, paleta toon (skin, hoodie teal `#14b8a6`, pants, shoes, hair plum, drawstrings `#ff8c00`), ojos/cejas/boca/blush con shape keys, pelo y cuello de sudadera.
- **Acciones**: `idle, walk, walk_bouncy, walk_march, run, wave, point, present, cheer, dance, nod, jump` (todas loop, in-place; el avance lo aporta `PackRoot`).
- **Expresiones**: `neutral, smile, happy, wink, surprised, angry, sad, blink` (morph targets en `MioEye_L/R`, `MioBrow_L/R`, `PixelMouth`).
- **Licencia**: asset interno del proyecto; no es CC0. La malla fuente fue aportada por el usuario.
