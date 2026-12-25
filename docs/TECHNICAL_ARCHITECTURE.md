# Technical architecture

The design below is approved. Only the parts listed under "What exists now" are built. The [roadmap](DEVELOPMENT_ROADMAP.md) shows when each system arrives.

## What exists now

- `project.godot`: engine settings and layer names
- `ui/briefing.tscn`: the first screen, which introduces the current mission
- `core/main.tscn`, `core/main.gd`: the scene during a mission. It loads the level and holds the camera, player controller, HUD and menu
- `core/save_game.gd`: writes a running mission to a file and puts it back
- `missions/`: the `MissionManager` autoload, `MissionData`, `ObjectiveData` and the three missions
- `core/player_controller.gd`: selection, orders and the object under the mouse
- `core/sound.gd`: plays a sound at a place
- `core/import_materials.gd`: gives imported models the shared materials
- `core/events.gd`: the `Events` autoload, for noises, shouting, the alarm, people who join the team and messages to the player
- `core/state.gd`, `core/state_machine.gd`: states for operatives and enemies
- `abilities/`: `Ability`, with climb, swim, whistle, fight, silent takedown, carry bodies, disguise and distract guards
- `actors/shared/actor.gd`: movement and footsteps, shared by operatives and enemies
- `actors/shared/character_model.gd`: the visible person: model, animations and clothes
- `actors/shared/health.gd`: health, and whether someone is active, unconscious or dead
- `combat/`: `WeaponData`, the rifle and bullet tracers
- `actors/enemies/`: the guard, its twelve states and `EnemyData`
- `stealth/`: `Perception` (sight and hearing), `VisionCone`, `WatchMarker` and `Alarm`
- `core/visible_ray.gd`: ray casts that ignore anything hidden from the player
- `camera/tactical_camera.gd`: pan, rotate, zoom and keeping out of geometry
- `camera/building_view.gd`: opens the building the selected operative is in
- `interaction/interactable.gd`: base class for everything an operative can use
- `inventory/`: `Inventory`, `ItemData` and the items
- `levels/components/`: `Building`, `Storey`, door, item container, pickup, window, ladder, climbable wall, water, patrol route, hiding place, campfire, sabotage point, entry zone, extraction zone and `Scatter`
- `levels/buildings/`: the farmhouse, barn, round bunker, warehouse, submarine pen, hut on stilts and radio shack, which levels can share
- `levels/mission_01/` to `levels/mission_03/`: the levels of the missions, with their maps and briefing pictures
- `actors/operatives/`: the operative scene, `CharacterData` (ID, name, model, speeds, inventory slots and abilities so far) and the data of the Green Beret, the Spy and the informant of mission 3
- `ui/`: the theme, briefing, HUD with its operative cards, action bar, minimap, peek view and highlights, inventory panel, objective list, mission menu and volume slider
- `levels/test/`: `courtyard.tscn` for movement and `house.tscn` for interaction and traversal, and `stealth.tscn`, which adds guards, cover, haystacks and an alarm to the house
- `tests/`: the test runner, and tests for the project, movement, controls, house, traversal, looking, stealth, combat, items and other tricks, animation, sound, the Spy, all missions and saving. `mission_test.gd` is the base for tests of a whole level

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
| `levels/buildings/` | Buildings shared by levels |
| `levels/test/` | One small test level per system |
| `levels/mission_01/` to `levels/mission_03/` | The missions |
| `assets/` | Imported models, textures, materials, audio, fonts and pictures for the interface |
| `art_source/` | Scripts that build the models and pictures, hidden from Godot |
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

**Navigation.** Doors, ladders, windows and water are links or regions on named navigation layers. A character's abilities set the layers on their `NavigationAgent3D`, so pathfinding only returns routes they can take. After changing level geometry, select the `NavigationRegion3D` and press **Bake NavigationMesh**. When an operative reaches a door link, the door opens and they walk on. Ladders, windows and climbable walls are `TraversalLink`s: a state moves the operative along fixed points until they are across. A `WireFence` is one whose link is off until someone cuts it. Its spot must have a way on both sides, or the link leads nowhere.

Special routes and water have a travel cost of 1000, so ordinary orders avoid them when any normal route exists. Use travel cost for this, because the enter cost of a link has no effect in Godot 4.8. Water becomes cheap while someone swims in it or has been ordered into it, so swimmers can cross to either bank. `Water.set_wanted()` keeps the list of reasons.

The mesh allows steps of up to 0.1 m, because that is what a character body can climb. Anything higher needs a ramp as its collision shape, including stairs. It also needs 1.8 m of headroom plus 0.1 m for rounding. In mission 3 the eave of the hut hangs lower above its stairs, so that mesh is baked with an `agent_height` of 1.7 m.

**States.** `StateMachine` runs one child `State` at a time. An operative is on the ground, crossing a `TraversalLink`, swimming, attacking, busy with the hands or dead.

**Abilities.** An ability is a scene listed in `CharacterData`. It has an ID, a name, an icon and the navigation layers it opens up. Abilities the player triggers, such as the whistle, extend `Ability`, set an input action and override `activate()`. All others have a hint, which the button in the action bar shows. An ability can also hide its operative from guards in plain sight, with `fools()`, and remember its state in saved games.

**Water.** `Water` is a rectangle with its own navigation region. Its mesh joins the banks where they are at most 0.2 m higher. Where banks slope, `overlap` lets the visible surface continue under them. Higher banks, such as a quay, need a ladder: a `TraversalLink` on the swim layer with a travel cost of 2. `holes` are the parts of the rectangle that are land. Swimming ignores collisions, so do not put obstacles in the water yet.

**Camera.** The camera only corrects itself when it would end up under geometry. It then moves in front of the wall, or above the roof if there is no room. A building that merely blocks the view does not move it.

**Interaction.** Usable objects extend `Interactable`, a physics body with a prompt and an `interact` method. The operative walks over and calls `interact` when within reach. Guards carry one as a child, `EnemyInteraction`, which decides what a click does from the abilities of the operative: attack, talk, pick up the body or take its uniform. `Operative.work_on()` keeps the hands busy before something happens, as sabotage does.

**Looking.** An `Interactable` with something to see returns a `look_prompt()` and overrides `look()`, which is called within reach, like `interact()`. Openings call `Operative.peek()` with a place on the far side and a direction. The `PeekView` puts its camera there; it shares the world with the game and only draws while it is open. A `WatchMarker` asks every guard with `Perception.view_of()`, which uses the same distances, angles and rays as their sight.

**Items.** `ItemData` says what an item does: `heals`, `rings` for noise makers, `enjoyed_for`, `sedates` and `sleeps_on` for lures, or `goes_into` and `makes` for what is mixed with another item. Tools do nothing in the backpack: `Door` looks for lock picks and `WireFence` for wire cutters. Whatever has an `Inventory` can be searched by setting `Operative.searching`: chests, guards who are down and colleagues. Give a guard items with `carries`, and clear `leaves_post` for one who must not be lured. `Pickup.drop()` puts an item on the ground. It joins the `lures` group if guards like it, which `Perception` checks, and the `dropped` group, which saved games contain.

**Actions with a target.** `PlayerController.choose_target()` lets the next click choose a place, for the look button and for throwing. Use it for future tools as well.

**Doors.** A door cuts a gap in the navigation mesh and bridges it with a link. Locking a door turns the link off, so pathfinding treats it as a wall. With `breaking_noise`, a lock can also be broken without the key. A door can set a fact when it is opened.

**Perception.** Each enemy checks distance, then angle, then line of sight, ten times per second. Checks are staggered between enemies. Seeing an operative raises suspicion from 0 to 1. Noises are events with a position and a radius.

**Enemy states.** Idle, Patrol and Return are calm states: they turn to Suspicious when suspicion passes 0.35 or a noise is heard. At full suspicion, every state except Alert and Combat turns to Alert. Held and Down switch the senses off.

**Placing guards.** Add `enemy.tscn` to a level and turn it to face its post. For a patrol, add a `PatrolRoute` with `PatrolPoint` children and select it as the guard's route. For a post on a tower or a roof, set `lookout_height` to its height above the ground, so that the guard watches the ground and the cone is drawn there. To make another kind of enemy, duplicate `sentry.tres` or `camp_guard.tres` and change its values: model, weapon, senses and voice. The disguise copies the uniform from the model. `sits` is for a guard with a seat behind it. An officer has a higher `rank`.

**A patrol in line.** Give all men the same route, and set each man's `leader` to the one in front of him. `Enemy.guard_ahead()` skips those who are down. Use a closed route: where it turns back on itself, the leader walks through his men.

**Undergrowth.** Put a large bush from `levels/nature/` in a level to hide whoever crouches in it. It holds a low shape on the `sight_blockers` layer, so people walk through it.

**Combat.** `Health` reports damage and going down through signals. It does not know who it belongs to. A guard's weapon is a `WeaponData` resource, chosen in `EnemyData`. Guards aim at a point they can see at that moment, or do not fire.

**Bodies.** Guards who are down join the `bodies` group, which `Perception` checks. While a guard is carried, `carrier` is set and the operative moves the body along. To add a hiding place, put `hiding_place.tscn` in a level under the `NavigationRegion3D` and bake again.

**Animation.** The current state decides what an actor looks like: `animate()` runs every frame and picks an animation by name. Walking and running play at the speed of the actor, so feet do not slide, and the step continues when the gait changes. A new state overrides `animate()`, or `standing_animation()` for a guard who may also walk. Animations never decide anything: damage and movement follow the state, so the game plays the same without them.

**Moving like a person.** `Actor.eased()` lets everyone gather speed, and slow down before a stop. Guards walk on through patrol points without a waiting time. `Actor.face()` turns at a limited speed, slower when standing, and `is_turning()` tells the state to show the steps of a turn. Orders still take effect at once.

**Clothes.** All models share one skeleton, so a disguise moves the body, equipment and helmet of the guard's model onto the operative's skeleton and keeps the operative's head (`CharacterModel.dress_like()`). It fools guards up to the `rank` of its owner, until `Events.uniform_missed` says that someone found that owner undressed. A guard who has lost his uniform shows his body in underwear (`undress()`).

**Sound.** `Sound.play()` plays something once at a place, with the distance it carries. The listener sits at the camera's focus point, not at the camera. Sounds go to the `Effects` or `Ambience` bus, and a limiter keeps loud moments from distorting. A noise that guards hear is still a separate event, `noise_made`, so give every new noise a sound as well.

**Alarm.** Add a plain node with the `Alarm` script to a level that should have an alarm. Without one, guards only warn those nearby.

**Buildings.** To make a building:

1. Add a node with the `Building` script to the `buildings` group, and set its footprint.
2. Add a `Storey` child per floor, from the ground up, with the roof last. Place each at its floor level.
3. Put walls, floors, contents and lamps directly under their storey.
4. Add outer walls to the `outer_walls` group, with +Z pointing outdoors.

`Building.is_secret()` tells whether a point is inside a building that is closed. The map and the highlights use it.

Hidden structure keeps casting shadows, so the lighting inside stays right. Mouse picking and the camera ignore it. Contents and actors on hidden storeys are hidden completely. Whoever swims below a building, as in the dock of the submarine pen, counts as on its ground floor.

**Ground.** `terrain.gdshader` mixes grass, earth, cobblestones, concrete slabs and water by a picture of the level, the earth map. Its red, green, blue and alpha channels are explained at the top of the shader. `Scatter` spreads plants and stones. The maps are drawn by the `land.py` of each level in `art_source/`, which also builds the land, coast and river. They share `art_source/ground_kit.py`. Land may be uneven, but must be level on both sides of cover, or guards look over it. What lies outside the playable area is in `Surroundings`, without collision.

**Worn surfaces.** Most materials use `weathered.gdshader`. It adds streaks, stains, damp feet of walls, moss and rust to a texture, by position in the world, so no two copies of a model look the same. Edges with a vertex colour of alpha 0 show the bare metal or stone under the paint. Set `world_mapped` for boxes built in Godot, which have no fitting UVs. Seas and rivers share `sea.gdshader`.

**Interface.** `ui/theme.tres` is the theme of the whole project. Buttons for actions are `ActionButton`s: they send the same input action as the key they show, so there is one way through the code for both. `ActionBar` builds its buttons from the abilities of the selected operative, and there is one `OperativeCard` for each operative. The `Minimap` shows `MissionData.map`, a picture of `map_area` from above.

**Pictures of a level.** After changing how a level looks, retake its map and its briefing picture:

```
godot --path . --resolution 1600x900 --script art_source/ui/level_pictures.gd -- mission_02
```

## Performance

The game is limited to 60 frames per second (project setting **Application > Run > Max FPS**), and the 3D view to 1200 lines (`MAX_LINES` in `core/main.gd`) with smooth edges (MSAA 4x, in the project settings). Measured in the first version of mission 1, without smooth edges, on a 3840 x 2160 screen, with an RTX 5070 Ti Laptop:

| | Graphics card load | Graphics card power |
|---|---|---|
| Without limits | 96% | 138 W |
| 60 frames per second | 29% | 49 W |
| 60 frames per second and 1440 lines | 21% | 34 W |

| 30 frames per second and 1440 lines | 18% | 22 W |

The picture of an open peek view adds about 9 W, measured in mission 3. It costs nothing while it is closed.

The benchmark scene of the new look needs 49 W at 60 frames per second, against 37 W for mission 1 on the same day. With smooth edges, 1200 lines look the same as 1440 and save 6 W, so the whole game now uses both. Finer shadows and indirect light (SSIL) were left out because they cost much and showed little.

With the new look of Phase 11, the first two missions need 38 W at 60 frames per second and 24 W at 30, with a load of 23% and 12%. The jungle camp needs 40 W and 25 W. With smooth edges at 1200 lines, the harbour needs 38 W and the jungle camp 40 W. Mission 1 in the look of Phase 14 needs 47 W, and 56 W while a peek view is open; a frame takes 3.4 ms on the graphics card. The harbour in that look needs 43 W, 52 W and 2.9 ms, and the jungle camp 43 W, 50 W and 2.9 ms. The new buildings and props did not change these figures by more than 1 W.

In the final check of Phase 14, no view of any mission needed more than 3.2 ms on the graphics card at 3840 x 2160. With every guard searching, the slowest frame took 29 ms. A mission loads in about one second and uses up to 560 MB of video memory, and loading missions again and again uses no more.

Two settings were left out because they cost much and showed little: a size for the sun (`light_angular_distance`) and glow in the harbour.

Lamps with shadows are the most expensive part of a level for the processor. Their shadows are only redrawn when something within their range changes, so do not set properties of walls and props every frame, not even to the same value.

## Characters

All operatives share one scene. A `CharacterData` resource holds the name, portrait, model, animations, speeds, health, melee values, abilities and starting equipment.

Each ability is a scene. The HUD lists the abilities of the selected operative. Abilities that take time have their own operative state, such as `AttackState`, which decides whether new orders may interrupt it.

Rules:

- No code checks which character it is dealing with. It checks for an ability, such as `climb`.
- Adding a character means one data file plus any new abilities. The Spy was added this way. What was missing was added for every character: saving the state of abilities, and clothes that can change.
- Someone to rescue is an operative as well, with `joins_on` set to a fact. They join the `operatives` group once it is true, and everything that goes through the team, such as orders, cards, guards and the extraction zone, looks at that group. With a `death_fact` in their data, a mission can require that they live.

## Missions and levels

A `MissionData` resource holds the title, briefing, level, camera bounds, objectives and next mission. The operatives are placed in the level.

Objectives wait for a **fact**, such as `radio_disabled`. Anything in the level can set that fact, so new solutions need no change to the mission. These set facts today:

- `SabotagePoint`: when used
- `ItemData`: when an operative takes the item
- `Door`: when opened for the first time
- `CharacterData`: when the character dies
- `EntryZone`: once any operative has been inside
- `ExtractionZone`: while the whole team is inside
- the alarm: `alarm_raised`

An objective can be optional, and can be something to **avoid**. A required objective to avoid is how a mission gets a failure condition. A mission also fails when all operatives are down.

To make a mission:

1. Build a level in `levels/mission_<number>/`, with its operatives, and bake its navigation mesh.
2. Create a `MissionData` resource in `missions/` that points to the level. Give it a map and a picture with the script under **Pictures of a level**.
3. Set it as the next mission of the one before.

**Saving.** Every node with a `save_id` looks after its own state in `save_state()` and `load_state()`. Loading starts the level afresh and then restores each node. IDs are permanent and unique within a level, and a test checks that. After a change that old files cannot survive, raise `SaveGame.VERSION`; old files are then ignored.

## Layers

| # | Physics (3D) | Navigation (3D) |
|---|---|---|
| 1 | world | walk |
| 2 | operatives | door |
| 3 | enemies | climb |
| 4 | interactables | vault |
| 5 | sight_blockers | swim |
| 6 | triggers | ladder |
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
| 11 | Buildings open around the selected operative only | The player learns what is inside by going in |
| 12 | Ordinary orders avoid ladders, windows, climbs and water | In a stealth game, the player should choose when to be exposed |
| 13 | Models are built by scripts in `art_source/`. `library.blend` is only a result of them | Changes are readable in Git, and one change to the skeleton reaches everyone |
| 14 | The camera has a 26 degree view, from far away | Close to the flat view of the reference pictures. With the default 75 degrees, people lean outwards at the edges of the screen |
| 15 | Seeing the edge of a cone matters more than seeing all cones, so only the watched guard shows one | Thirteen cones at once would hide the harbour. V shows all |
| 16 | Buttons send input actions instead of calling the game | Mouse and keyboard cannot drift apart, and the keys stay changeable |
| 17 | Leaves are pictures of modelled twigs on bent cards, lit as one round shape | Crowns with volume for a few thousand triangles |
| 18 | Grass takes its colour from the same function as the ground (`meadow.gdshaderinc`) | No visible edge between blades and ground |
| 19 | Fences only cut the navigation mesh and have no collision | They stop everybody, but guards see through them |

## Main risks

| Risk | Plan |
|---|---|
| Seeing inside multi-storey buildings | Works in the Phase 2 test house. Inner walls can still block the view from low angles |
| Amount of character animation | One shared skeleton. Animations from two free libraries are fitted to it by script |
| Moving across ladders, windows and doors | Works, with one climbing animation for ladders, walls and windows |
| Detection that feels unfair | Cones and suspicion are visible, with values in `EnemyData`. Needs playtesting |
| Many guards at once | Measured on an RTX 5070 Ti Laptop: with 52 animated guards, a frame of the test level takes 4.5 ms. The missions with all graphics take about 2.4 ms per frame on the graphics card at 1440 lines on the same computer. Not yet tested on slower computers |
