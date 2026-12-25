# Development roadmap

One phase at a time. A phase is finished when its "done when" is true, its tests pass, and the documentation is up to date. The HUD grows with each phase.

| Phase | Builds | Done when | Status |
|---|---|---|---|
| 0. Foundation | Git, project settings, folders, documents, test runner | Project opens and tests run without errors | Done |
| 1. Movement | Camera, selection, walk, run, crouch | You can navigate a grey-box courtyard | Done |
| 2. Interaction | Doors, containers, items, inventory, building storeys | You can search a two-storey house | Done |
| 3. Traversal | Ability system, ladders, windows, climbing, swimming | You can enter a building by three routes | Done |
| 4. Stealth and AI | Vision, hearing, patrols, all guard states | You can sneak past, distract and escape guards; 50 guards measured | Done |
| 5. Combat | Melee, takedowns, damage, carrying and hiding bodies, alarms | Guards react to bodies and alarms | Done |
| 6. First mission | Objectives, success and failure, transitions, pause menu, save and load | One mission is winnable in at least three ways | Done |
| 7. Second operative | One new character | They work without changes to the base character code | Done |
| 8. Sound | Footsteps, shots, alarm, guard voices, ambience, volume | You can play by ear: every noise guards react to is audible | Ready to playtest |
| 9. Characters | Models and animations for operatives and guards | Every state of an operative or guard is recognisable by its movement | Ready to playtest |
| 10. Environment | Buildings, terrain, props, lighting | The first mission has no placeholder boxes left | Ready to playtest |
| 11. More missions | The harbour, with the new look and screen layout, then a jungle camp | Both are winnable in at least three ways, and both missions look like the reference pictures | Ready to playtest |
| 12. Shared mechanics | What every operative can do in [Commandos 2](REFERENCE_ANALYSIS.md): looking through openings, tying up, searching, lures, first aid and swapping items | You can plan a way into a building without entering it, and get past a guard without fighting | Ready to playtest |
| 13. Realistic people | Detailed faces and clothes, natural movements, gentle starts, stops and turns | Everyone moves like a person, and you can still tell from above what a guard is doing | Ready to playtest |
| 14. Visual overhaul | Realistic plants, ground, buildings and light in the style of the reference pictures, in the steps below | All three missions have the new look, and nothing plays differently | All missions approved; buildings, props and final checks ready to playtest |
| 15. More solutions | Step by step: rules for uniforms and officers, and the harbour reworked around them (done); tools that everyone can use (done); the other four operatives; more weapons and traps | Every mission can be won in clearly different ways, with different operatives and tools | Rules, harbour and tools ready to playtest |
| 16. Release | Settings, balancing, slower computers, final title | | |

## Steps of the visual overhaul

1. Analysis. Done.
2. Benchmark scene: one farm that shows the new look with the real camera and characters. Approved.
3. Generator: more trees, bushes, rocks, grass and fences, a saved Blender library, and a gallery of everything. Approved.
4. Materials and light for every mission. Done, together with step 6.
5. The remaining buildings and props. Ready to playtest.
6. The missions, one at a time: the radio station (approved), the harbour (approved), the jungle camp (approved).
7. Final checks of looks, play and speed. Done, ready to playtest.

## Needed from the designer

| Before | Needed |
|---|---|
| Phase 15 | Whether the harbour is fun now, and not too hard |
| Phase 15 | Approval of, or changes to, the three proposed missions and the Spy |
| Phase 15 | Who the other four operatives are |
| Phase 16 | How many missions there will be, and their settings after the harbour and the jungle camp |
