# Game design

This document describes the intended game. The [roadmap](DEVELOPMENT_ROADMAP.md) shows what exists today.

## Vision

The player controls specialised Allied operatives who infiltrate enemy-held locations, sabotage installations, rescue prisoners and gather intelligence. The aim is the depth, atmosphere and freedom of Commandos 2.

Gameplay quality, modular systems and flexible level design come before visual complexity.

## Pillars

1. **Observe, plan, act.** The player can study a situation before committing.
2. **Several solutions.** No objective depends on one mandatory sequence of actions.
3. **Readable enemies.** The player can see why a guard noticed something.
4. **Specialists.** Each operative opens different routes and methods.

## Controls

| Input | Use |
|---|---|
| Click | Walk to a point, use an object, or select an operative |
| Double-click | Run. A crouching operative stands up first |
| C | Crouch or stand |
| 1 to 6 | Select an operative |
| I | Open or close the inventory |
| T | Whistle (Green Beret) |
| V | Show or hide the vision cones of all guards |
| W A S D or arrow keys | Move the camera |
| Q / E, or drag with the middle mouse button | Rotate the camera. Dragging also tilts it |
| Mouse wheel | Zoom |
| F | Move the camera to the selected operative |

All of these can be changed in the Input Map in the project settings.

## Operatives

The game will have six operatives. Several can be in a level at once, and unselected ones stay in the world and remain vulnerable.

Everyone can walk, run, crouch, use objects, climb ladders and climb through windows.

**Green Beret (first operative):** climbing walls, swimming, whistling to distract guards, melee combat, stealth takedowns, and carrying and hiding bodies.

The other five are still to be designed.

## Interaction

- Pointing at an object shows what a click will do, such as "Open door".
- The operative walks to the object and uses it once within reach. Walls block reaching.
- Doors open when an operative walks through them. A locked door needs its key, and stays unlocked afterwards.
- Searching a container shows its items next to the operative's own. Clicking an item moves it across. Moving away ends the search.
- Each operative has a limited number of inventory slots. The Green Beret has eight.
- The game does not pause while the inventory is open.

## Getting around

| Route | Who |
|---|---|
| Doors and stairs | Everyone |
| Windows with a frame | Everyone |
| Ladders | Everyone |
| Climbable walls, such as ivy | Operatives who can climb walls |
| Water | Operatives who can swim, on the surface only |

- Clicking a ladder, window or climbable wall always uses it, starting from the end that is the shortest walk away.
- An ordinary move order prefers doors and stairs, however long the walk. It uses another route only when there is no other way. The player therefore decides when to take a risk.
- A climb cannot be interrupted. A new order is carried out afterwards.
- Swimming operatives cannot crouch, but can pick up things within reach.

## Buildings

A building opens up when the selected operative goes inside: higher storeys and the walls facing the camera disappear. From outside it stays closed, so the player must go in or look through an opening to know what is there.

## Stealth

- **Vision:** guards see in a cone that walls and closed doors block. The near part sees everyone. The far part misses crouching and swimming operatives. Low walls hide crouching operatives.
- **Hearing:** actions make noise with a radius. Running carries 9 m, walking 2.5 m and a whistle 12 m. Crouching is silent. Walls and floors halve these distances.
- **Suspicion:** builds while a guard can see an operative and fades when they cannot. It builds in a quarter of a second up close and in two seconds at the edge of the cone. Alerted guards are three times as quick.
- **Signs:** the cone turns from green to yellow to red. A guard shows "?" when suspicious and "!" when alerted.
- **Calling for help:** a guard who recognises an operative shouts, and guards within 15 m come to search.
- **Bodies:** a guard who finds a body raises the alert, so bodies are worth hiding.
- **Alarm:** guards can raise an alarm that affects the whole level.

### Guard behaviour

| State | What the player sees |
|---|---|
| Idle / Patrol | Standing guard or following a route |
| Suspicious | Stops and looks |
| Investigate | Walks to what was seen or heard |
| Alert | Warns others and may raise the alarm |
| Combat | Attacks |
| Search | Checks around the last known position |
| Return to patrol | Walks back to the route |

## Missions

- Missions have primary and secondary objectives, and conditions for failure and success.
- Objectives describe an outcome, such as "the radio is disabled", not a method.
- The player can save during a mission.

The first mission must be winnable in at least three clearly different ways.

## Levels

Levels are large European wartime locations with several buildings, interiors, roofs, multiple entrances, hiding places, hazards and patrols.

## Interface

Selected operative, health, abilities, inventory, interaction prompts, objectives and a pause menu.

## Open questions

- Who are the other five operatives?
- What is the setting and story of the first mission?
- What happens when one operative dies: does the mission fail, or continue without them?
- What is the final title? "Commandos" is an existing game series, so a public release needs a different name.
