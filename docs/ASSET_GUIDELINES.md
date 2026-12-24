# Asset guidelines

Use simple placeholder shapes until a system works, and replace them afterwards.

## Visual direction

Stylised but realistic World War II: believable architecture, military installations and vegetation, with atmospheric lighting. Everything is worn, wet or dirty. No flags or symbols of any army or regime.

## Where files go

| File | Location |
|---|---|
| Scripts that build models, or Blender files | `art_source/` |
| Exported models (`.glb`) | `assets/models/` |
| Textures | `assets/textures/` |
| Godot materials | `assets/materials/` |
| Sound and music | `assets/audio/` |
| Icons, frames and portraits for the interface | `assets/ui/` |
| Fonts | `assets/fonts/` |

Files from elsewhere also need a line in the [credits](CREDITS.md).

Use `snake_case` names that go from general to specific, such as `door_wood_01.glb` or `wall_brick_corner.glb`.

Git LFS handles these file types automatically. If you add a new binary file type, add it to `.gitattributes` first.

## Changing the models

The models are built by Python scripts, so there are no Blender files to edit. After changing a script, run it from the project folder:

```
blender -b --factory-startup -P art_source/characters/build.py
blender -b --factory-startup -P art_source/props/build.py
```

Each replaces its files in `assets/models/`. Add `-- <folder>` to also save a picture of everything it made in that folder, for a quick look. `props/kit.py` holds the shared building blocks, `props/harbour.py` the models for the harbour, `props/jungle.py` those for the jungle, `props/items.py` the things people carry, and `props/build.py` everything else.

The other scripts explain themselves at the top:

| Script in `art_source/` | Makes |
|---|---|
| `props/polyhaven.py` | Light game models from Poly Haven downloads |
| `mission_01/earth_map.py`, `mission_02/land.py`, `mission_03/land.py` | The ground of each mission |
| `mission_02/sea_sound.py` | The sound of the waves |
| `mission_03/sounds.py` | The sounds of the jungle camp, from the downloads named in the credits |
| `ui/portraits.py`, `ui/frames.py` | Portraits, panels and buttons |
| `ui/level_pictures.gd` | The map and briefing picture of a mission. Runs in Godot |

A model made by hand in Blender works just as well. Follow the rules below.

## Blender to Godot

1. Work in metres at real-world scale. A standing person is about 1.8 m tall.
2. Model the front of an object facing **-Y** in Blender. It then faces +Z in Godot, which is the engine's convention for model fronts.
3. Put the origin where the object meets the world: between the feet for people, at the base for props, at the hinge for doors.
4. Apply rotation and scale before exporting.
5. Export as glTF Binary (`.glb`) with **+Y Up** on.

Godot does not read `.blend` files in this project, so export again after every change.

### Materials

Name a material in Blender after a file in `assets/materials/`, such as `wood`, and Godot uses that file for it. Any other name keeps the material from Blender. The textures repeat by the metre, so unwrap at real-world scale. Materials ending in `_wall` or `_floor` need no unwrapping and are meant for walls built in Godot.

### Collision

Add these endings to object names in Blender and Godot creates the collision on import:

| Ending | Result |
|---|---|
| `-col` | Visible mesh with exact collision, for static objects |
| `-convcol` | Visible mesh with simple convex collision |
| `-colonly` | Invisible exact collision |
| `-convcolonly` | Invisible convex collision |

Prefer simple shapes to exact ones.

### Buildings

- Make each storey, and the roof, a separate object so the game can hide the floors above the player.
- Make each outer wall a separate object facing outdoors, so the game can hide the ones nearest the camera.
- Use these sizes, which match the test house:

| Part | Size |
|---|---|
| Storey height, floor to floor | 3.0 m |
| Floor slab | 0.2 m thick |
| Wall | 2.8 m high, 0.3 m thick |
| Doorway | 1.3 m wide, 2.2 m high |
| Stairs | At least 1.4 m wide and no steeper than 40 degrees, with a ramp as collision |

### Characters

All human characters share one skeleton so that animations can be reused. It is defined in `art_source/characters/human.py`, and the animations in `animations.py`.

- To add a character, add a function and an entry to `build.py`, and choose the exported file as `model` in the character's data.
- Every character needs the same animation names. A test plays them.
- Separate meshes, such as `Helmet` and `Rifle`, can be shown and hidden. Materials called `clothes` and `trousers` can be recoloured.

## Poly Haven

Poly Haven assets are CC0, so they can be used commercially without attribution.

- Start with 1K or 2K textures. Use 4K only where the camera gets close enough to show it.
- Import normal maps in the OpenGL format ("GL"), which is what Godot expects.
- Also take the "ARM" texture. It holds shadows, roughness and metal in one file, which suits an `ORMMaterial3D`.
- In the import settings, choose VRAM compression and mipmaps, and turn on "Normal Map" for normal maps.
- Scanned models have far too many polygons. Reduce them with `props/polyhaven.py`: 400 to 900 faces are enough for this camera.
- Poly Haven will not cover period buildings, vehicles, weapons and uniforms. Plan to model those in Blender.

## Icons

Icons are `.svg` files of 96 x 96 in one colour, `#ddd6b8`. Only the warning triangle is white, because the game colours it. After importing a new one, turn on "Mipmaps", or it flickers when drawn small.

## Other sources

Check the licence before adding anything from elsewhere, and record the source and licence in the [credits](CREDITS.md). Read the licence inside the download too: it can differ from the web page.

### Sound

Use mono `.ogg` files for sounds at a place in the world. End the name of a repeating sound with `_loop` and turn on "Loop" in its import settings. Several versions of one sound go into an `AudioStreamRandomizer`, such as `footstep_ground.tres`.
