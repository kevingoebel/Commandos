# Asset guidelines

Use simple placeholder shapes until a system works. Detailed art comes in Phase 8.

## Visual direction

Stylised but realistic World War II Europe: believable architecture, military installations and vegetation, with atmospheric lighting.

## Where files go

| File | Location |
|---|---|
| Blender source (`.blend`) | `art_source/` |
| Exported models (`.glb`) | `assets/models/` |
| Textures | `assets/textures/` |
| Godot materials | `assets/materials/` |
| Sound and music | `assets/audio/` |

Use `snake_case` names that go from general to specific, such as `door_wood_01.glb` or `wall_brick_corner.glb`.

Git LFS handles these file types automatically. If you add a new binary file type, add it to `.gitattributes` first.

## Blender to Godot

1. Work in metres at real-world scale. A standing person is about 1.8 m tall.
2. Model the front of an object facing **-Y** in Blender. It then faces +Z in Godot, which is the engine's convention for model fronts.
3. Put the origin where the object meets the world: between the feet for people, at the base for props, at the hinge for doors.
4. Apply rotation and scale before exporting.
5. Export as glTF Binary (`.glb`) with **+Y Up** on.

Godot does not read `.blend` files in this project, so export again after every change.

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

All human characters share one skeleton so that animations can be reused. It is defined with the first character model. Do not animate characters before then.

## Poly Haven

Poly Haven assets are CC0, so they can be used commercially without attribution.

- Start with 1K or 2K textures. Use 4K only where the camera gets close enough to show it.
- Import normal maps in the OpenGL format ("GL"), which is what Godot expects.
- Poly Haven will not cover period buildings, vehicles, weapons and uniforms. Plan to model those in Blender.

## Other sources

Check the licence before adding anything from elsewhere, and record the source and licence in this document.
