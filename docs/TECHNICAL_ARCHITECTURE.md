# Technical architecture

The design below is approved. Only the parts listed under "What exists now" are built. The [roadmap](DEVELOPMENT_ROADMAP.md) shows when each system arrives.

## What exists now

- `project.godot`: engine settings and layer names
- `core/main.tscn`: the main scene, which holds the test level, camera, player controller and HUD
- `core/player_controller.gd`: selection and orders
- `camera/tactical_camera.gd`: pan, rotate, zoom and keeping out of geometry
- `actors/operatives/`: the operative scene, `CharacterData` (name and speeds so far) and the Green Beret's data
- `ui/hud.tscn`: selected operative, stance and controls
- `levels/test/courtyard.tscn`: the movement test level
- `tests/`: the test runner, and tests for the project, movement and controls

The state machine is added in Phase 3, when operatives first need more than moving and standing still.

## Folders

Code is grouped by feature: a system's scenes, scripts and resources sit together.

| Folder | Contents |
|---|---|
| `core/` | Main scene, autoloads, state machine |
| `actors/shared/` | Parts used by operatives and enemies, such as health and movement |
| `actors/operatives/`, `actors/enemies/` | The operative scene and data, and the enemy scene, states and types |
| `abilities/` | One folder per ability |
| `camera/`, `interaction/`, `stealth/`, `combat/`, `inventory/`, `missions/`, `ui/` | One system each |
| `levels/components/` | Reusable level parts: doors, ladders, storeys, patrol routes, spawns |
| `levels/test/` | One small test level per system |
| `levels/mission_01/` | The first mission |
| `assets/` | Imported models, textures, materials and audio |
| `art_source/` | Blender files, hidden from Godot |
| `tests/` | Headless tests |

## Scenes

```
Main
├─ World               the current level is loaded here
├─ TacticalCamera
├─ PlayerController    turns input into orders for the selected operative
└─ UI

Operative / Enemy (CharacterBody3D)
├─ CollisionShape3D, NavigationAgent3D, Model
├─ StateMachine        one small script per state
├─ Health, Inventory
├─ Abilities           operatives only
└─ Perception          enemies only
```

## Systems

**Orders.** `PlayerController` is the only place that reads gameplay input. It gives orders to the selected operative.

**Navigation.** Doors, ladders, windows and water are links or regions on named navigation layers. A character's abilities set the layers on their `NavigationAgent3D`, so pathfinding only returns routes they can take. After changing level geometry, select the `NavigationRegion3D` and press **Bake NavigationMesh**. When an agent reaches a link, a traversal state takes over until they are across.

**Camera.** The camera only corrects itself when it would end up under geometry. It then moves in front of the wall, or above the roof if there is no room. A building that merely blocks the view does not move it; Phase 2's storey hiding deals with that.

**Interaction.** An `Interactable` component declares its prompt, duration, and required ability or item. Unconscious and dead enemies use the same component.

**Perception.** Each enemy checks distance, then angle, then line of sight, several times per second. Checks are staggered between enemies. Noises are events with a position and a radius.

**Combat.** `Health` tracks alive, unconscious and dead. Weapons are data resources, added with the first weapon.

**Buildings.** Each storey is a separate node. Storeys above the active floor are hidden but keep casting shadows, and mouse picking ignores them.

## Characters

All operatives share one scene. A `CharacterData` resource holds the name, portrait, model, animations, speeds, health, melee values, abilities and starting equipment.

Each ability is a scene with the same interface: can it be used, start, cancel, finished. The HUD builds its buttons from the operative's ability list.

Rules:

- No code checks which character it is dealing with. It checks for an ability, such as `climb`.
- Adding a character means one data file plus any new abilities.

## Missions and levels

A `MissionData` resource holds the briefing, level, available operatives, objectives, failure conditions and next mission.

Objectives wait for a **fact**, such as `radio_disabled`. Anything in the level can set that fact, so new solutions need no change to the mission.

Objects whose state must be saved have a permanent ID from the day they are introduced.

## Layers

| # | Physics (3D) | Navigation (3D) |
|---|---|---|
| 1 | world | walk |
| 2 | operatives | door |
| 3 | enemies | climb |
| 4 | interactables | vault |
| 5 | sight_blockers | swim |
| 6 | triggers | |
| 7 | water | |

## Conventions

- Files and folders: `snake_case`. Classes and nodes: `PascalCase`.
- All GDScript is statically typed. The editor warns about untyped declarations.
- Parents call their children's methods. Children tell parents through signals.
- Values a designer may want to tune are exported or stored in resources.
- New logic gets a test in `tests/`.

## Decisions

| # | Decision | Reason |
|---|---|---|
| 1 | Click-to-move, with keyboard for camera, stance and abilities | Suits several operatives and an elevated camera |
| 2 | Saving during a mission, with quicksave built in Phase 6 | Expected in this genre, and costly to add late. Permanent IDs come first |
| 3 | One operative scene plus data, not a class per character | Six characters without changing the controller |
| 4 | Objectives wait for outcomes, not steps | Supports several solutions |
| 5 | Two autoloads at most: `Events` and `MissionManager` | Everything else resets with the level. Each is added when first needed |
| 6 | Jolt physics, set explicitly | The project does not depend on the engine's default |
| 7 | Blender files are exported to `.glb`; direct `.blend` import is off | Opening the project does not require Blender |
| 8 | A small built-in test runner instead of an add-on | Avoids a dependency |
| 9 | Operatives pass through each other | They cannot block each other in doorways |
| 10 | Navigation cells are 0.1 m, not the default 0.25 m | Keeps ordinary doorways passable. Every navigation mesh must use the same size |

## Main risks

| Risk | Plan |
|---|---|
| Seeing inside multi-storey buildings | Prototype in Phase 2 |
| Amount of character animation | One shared skeleton and animation set |
| Moving across ladders, windows and doors | Dedicated states, each with a test level |
| Detection that feels unfair | Visible cones and suspicion, with values in data files |
| Many guards at once | Measure with 50 guards in Phase 4 |
