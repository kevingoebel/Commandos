# Asset guidelines

Use simple placeholder shapes until a system works, and replace them afterwards.

## Visual direction

Stylised but realistic World War II: believable architecture, military installations and vegetation, with atmospheric lighting. Everything is worn, wet or dirty. The benchmark scene, `levels/benchmark/play.tscn`, shows the look that new models have to match: medium detail, natural and slightly faded colours, late sun. No flags or symbols of any army or regime.

## Where files go

| File | Location |
|---|---|
| Scripts that build models, or Blender files | `art_source/` |
| Exported models (`.glb`) | `assets/models/` |
| Textures | `assets/textures/` |
| Godot materials | `assets/materials/` |
| New models, by kind | `assets/models/vegetation/`, `environment/` and `buildings/` |
| Plants and fences ready to place, with their collision | `levels/nature/`, `levels/components/` |
| Sound and music | `assets/audio/` |
| Icons, frames and portraits for the interface | `assets/ui/` |
| Fonts | `assets/fonts/` |

Files from elsewhere also need a line in the [credits](CREDITS.md).

Use `snake_case` names that go from general to specific, such as `door_wood_01.glb` or `wall_brick_corner.glb`.

Git LFS handles these file types automatically. If you add a new binary file type, add it to `.gitattributes` first.

## Changing the models

The models are built by Python scripts, so there are no Blender files to edit. `art_source/library.blend` holds all generated models to look at, but it is written again every time. After changing a script, run it from the project folder:

```
blender -b --factory-startup -P art_source/props/build.py
blender -b --factory-startup -P art_source/characters/build.py -- <downloads>
```

Each replaces its files in `assets/models/`. For props, add `-- <folder>` to also save a picture of everything in that folder, for a quick look. For characters, see [below](#characters). `props/kit.py` holds the shared building blocks, `props/harbour.py` the models for the harbour, `props/jungle.py` those for the jungle, `props/items.py` the things people carry, and `props/build.py` everything else.

The other scripts explain themselves at the top:

| Script in `art_source/` | Makes |
|---|---|
| `generate.py` | Everything of the new look, see [below](#generated-models) |
| `nature/twigs.py` | The pictures of leaves for trees and bushes |
| `benchmark/land.py` | The ground of the benchmark scene |
| `props/polyhaven.py` | Light game models from Poly Haven downloads |
| `mission_01/land.py`, `mission_02/land.py`, `mission_03/land.py` | The ground of each mission |
| `mission_02/sea_sound.py` | The sound of the waves |
| `mission_03/sounds.py` | The sounds of the jungle camp, from the downloads named in the credits |
| `ui/portraits.py`, `ui/frames.py` | Portraits, panels and buttons |
| `ui/level_pictures.gd` | The map and briefing picture of a mission. Runs in Godot |

A model made by hand in Blender works just as well. Follow the rules below.

### Generated models

```
blender -b --factory-startup -P art_source/generate.py
blender -b --factory-startup -P art_source/generate.py -- tree_oak_01 environment/rocks
```

The first makes everything in a few seconds, the second only the named models and categories. Every model is one line in a table: its name, the function that makes it, a seed and its numbers. The tables are at the end of `nature/plants.py`, `nature/tropics.py`, `nature/rocks.py`, `props/farm.py` and the scripts in `buildings/`. The same numbers always give the same model.

To add a model:

1. Copy a line, and give it a new name and seed. Names go from general to specific and end in a number or a length: `tree_oak_03`, `fence_rail_6m`.
2. For something solid, add its size to `SOLID` in `generate.py`. Trees belong in `TRUNKS` and large bushes in `HIDES`, and then get a scene in `levels/nature/`.
3. Run the script, let Godot import the files, and open `levels/gallery/play.tscn` with F6 to see it at game distance.

The script stops with an error when a model has more triangles than its category allows. The limits and every model are in the [asset catalogue](ASSET_CATALOGUE.md).

Trees are solid and large bushes hide whoever crouches in them, but only as the scenes in `levels/nature/`. The bare models do neither, so keep them to places nobody can reach. Small ones hide nobody and must look too low for it. Rail fences stop people but not their view, so use the scenes in `levels/components/`. Other fences, walls and hedges block both. `levels/components/scatter.gd` spreads grass, flowers, leaves and stones over the ground, each with a random size and direction, but never on the floor of a building. For grass in the colours of another country, give its `material` a copy of `blades.tres` with the `meadow_` colours of that ground, as `blades_north.tres` does for the harbour and `blades_jungle.tres` for the jungle camp.

## Blender to Godot

1. Work in metres at real-world scale. A standing person is about 1.8 m tall.
2. Model the front of an object facing **-Y** in Blender. It then faces +Z in Godot, which is the engine's convention for model fronts.
3. Put the origin where the object meets the world: between the feet for people, at the base for props, at the hinge for doors.
4. Apply rotation and scale before exporting.
5. Export as glTF Binary (`.glb`) with **+Y Up** on.

Godot does not read `.blend` files in this project, so export again after every change.

### Materials

Name a material in Blender after a file in `assets/materials/`, such as `wood`, and Godot uses that file for it. Any other name keeps the material from Blender. After adding a file there, select the models that use its name and choose **Reimport**, because Godot only looks for it while importing. Vertex colours make single planks, tiles and leaves lighter or darker. The textures repeat by the metre, so unwrap at real-world scale. Materials ending in `_wall` or `_floor` need no unwrapping and are meant for walls built in Godot.

The scripts give hard materials soft, worn edges by themselves:

- `EDGED` in `props/kit.py` lists these materials and how wide their edges are. A model changes all its widths at once with `round`.
- The edges have a vertex colour with alpha 0. There, `weathered.gdshader` shows `worn_colour`, as much as `wear` says.
- For pieces that stand in a row, such as `yard_wall`, set `joint` to half their length. The ends then stay flat, so no line shows between two pieces.
- Wood grain runs along the U direction. `GRAINED` lists the materials whose round pieces need this. If the grain in a picture is upright, set `turned` in the material.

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

The people and most of their movements come from Microsoft Rocketbox, and the other movements from Mesh2Motion. The scripts dress them, add the equipment and fit the movements to one skeleton, which all characters share.

`<downloads>` is a folder of your choice outside the project. The first run downloads the originals to it, about 600 MB.

| Script in `art_source/characters/` | Holds |
|---|---|
| `build.py` | The list of characters: body, heads, equipment and animations |
| `looks.py`, `people.py` | The pictures of clothes and faces, and the parts of a body |
| `human.py` | The skeleton, hats, helmets and the rifle |
| `animations.py`, `recordings.py` | The list of animations, and the downloaded movements they are made of |

- After a change to `looks.py`, add `paint` to the command: it writes the pictures in `assets/textures/` and the materials. To build only some characters, add their names.
- To add a character, add an entry to `CHARACTERS` in `build.py`, and choose the exported file as `model` in the character's data. In the import settings of the model, set "Import Script" to `core/import_materials.gd`, or the character stays white.
- To add an animation, add a line to the tables at the end of `animations.py`. Every operative needs the same animation names, and so does every guard. A test plays them.
- Every model has the mesh `Body` and one or more heads, `Head1` and up. With several heads, the guards of a level get different faces. `Kit`, `Helmet`, `Cap` and `Rifle` can be shown, hidden and passed on to a disguise.
- Portraits show the same people. Run `ui/portraits.py -- <downloads>` after changing an operative.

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
