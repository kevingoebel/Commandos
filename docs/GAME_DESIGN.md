# Game design

This document describes the intended game. The [roadmap](DEVELOPMENT_ROADMAP.md) shows what exists today, and the [reference analysis](REFERENCE_ANALYSIS.md) compares it with Commandos 2.

## Vision

The player controls specialised Allied operatives who infiltrate enemy-held locations, sabotage installations, rescue prisoners and gather intelligence. The aim is the depth, atmosphere and freedom of Commandos 2.

Gameplay quality, modular systems and flexible level design come before visual complexity.

## Pillars

1. **Observe, plan, act.** The player can study a situation before committing.
2. **Several solutions.** No objective depends on one mandatory sequence of actions.
3. **Readable enemies.** The player can see why a guard noticed something.
4. **Specialists.** Each operative opens different routes and methods.

## Controls

Every action also has a button on the screen, which shows its key.

| Input | Use |
|---|---|
| Click | Walk to a point, use an object, attack or talk to a guard, tie up or pick up a body, take a uniform, or select an operative |
| Double-click | Run. A crouching operative stands up first |
| Right-click, or R and then a click | [Look](#looking): through an opening, into a backpack, or who watches a place. Also stops looking, and cancels a throw |
| Tab | Mark everything usable and all guards |
| C | Crouch or stand |
| 1 to 6 | Select an operative |
| I | Open or close the backpack. Click an item to use, mix or throw it |
| T | Whistle (Green Beret) |
| G | Put down the body being carried |
| Esc | Pause menu |
| F5 / F9 | Quicksave / load the quicksave |
| V | Show or hide the vision cones of all guards |
| W A S D or arrow keys | Move the camera |
| Q / E, or drag with the middle mouse button | Rotate the camera. Dragging also tilts it |
| Mouse wheel | Zoom |
| F | Move the camera to the selected operative |

All of these can be changed in the Input Map in the project settings.

## Operatives

The game will have six operatives. Several can be in a level at once, and unselected ones stay in the world and remain vulnerable.

Everyone can walk, run, crouch, look through openings, use objects and items, throw lures, tie up and search guards, swap items, climb ladders and climb through windows.

All operatives can also swim, and carry and hide bodies. People to rescue cannot.

**Green Beret (first operative):** climbing walls, whistling to distract guards, melee combat and stealth takedowns. Starts with an alarm clock.

**Spy (second operative, proposal):** disguise and distraction. Treads softly, but cannot fight or climb walls. Starts with a packet of cigarettes and sleeping pills.

- **Disguise:** the Spy takes the uniform of a guard who is dead or unconscious, so someone else must deal with that guard first. Each guard has one uniform.
- A uniform fools guards while the Spy stands or walks. Crouching, running and climbing give the Spy away.
- **Ranks:** an officer knows the faces of his men, so a soldier's uniform does not fool him. An officer's uniform fools everyone. The Spy can change into a higher uniform.
- Guards who are searching or fighting are not fooled, and nobody is during an alarm.
- Working with the hands, such as sabotage or breaking a lock, gives the Spy away to every guard who sees it.
- When guards find the man without his uniform, or he wakes up, that uniform fools nobody any more. Hide him well, or take another uniform.
- **Distraction:** in uniform, the Spy can talk to a guard. The guard looks at the Spy until the Spy walks away, but still notices others in view. That is the moment for the Green Beret to come from behind.

The other four are still to be designed.

**People to rescue** can join the team during a mission. Until they are free they take no orders, and guards leave them alone. Afterwards they have a card and are ordered like an operative, with only the skills that everyone has.

## Interaction

- Pointing at an object shows what a click will do, such as "Open door".
- The operative walks to the object and uses it once within reach. Walls block reaching.
- Doors open when an operative walks through them. A locked door needs its key or lock picks, and stays unlocked afterwards. Picking a lock takes 6 seconds and is silent. Weak locks, such as that of a bamboo cage, can be broken without the key, which is loud.
- Sabotage and breaking a lock take 3 seconds on the knees, and picking up the goal of a mission 1.5 seconds. Kneeling is as hard to see as crouching. A new order ends the work, and nothing has happened then.
- Searching a container shows its items next to the operative's own. Clicking an item moves it across. Moving away ends the search.
- Each operative has a limited number of inventory slots. The Green Beret has eight.
- The game does not pause while the inventory is open.

## Looking

Looking is never noticed, and the game goes on meanwhile.

| Look at | Result |
|---|---|
| A door, window, ladder or climbable wall | The operative walks there and looks to the other side. A picture shows the view, and the mouse turns it. Locked doors have a keyhole. Moving away or a right-click ends it |
| A guard who is down | Shows what he carries |
| Another operative | Opens both backpacks, to swap items |
| A guard on duty | Says what kind of guard he is, which weapon he has, and whether something tempting would lure him away |
| Anything else | Leaves a mark on the ground that shows who sees that place, and their cones. Red: they see everyone. Yellow: only those who stand. Green: nobody. A second look removes it |

## Items

| Item | Use |
|---|---|
| Cigarettes | Thrown. A guard who sees them fetches them and smokes for 14 seconds, half as watchful as usual. They can be taken back from his pockets |
| Wine | Thrown. A guard who sees it drinks it and falls asleep, like an unconscious guard |
| Sleeping pills | Mixed into a bottle of wine in the same backpack, once |
| Drugged wine | Like wine, but the guard never wakes up. He can be carried and undressed without being tied |
| Alarm clock | Thrown. Rings after 8 seconds, and guards within 14 m come to look. Taking it back in time stops it, and it can be used again |
| Lock picks | Open any locked door, again and again |
| Wire cutters | Cut a hole in a wire fence in 4 seconds, again and again |
| First-aid kit | Heals all wounds |
| Tinned food | Gives back 40 health |
| Keys and papers | Open locks, or are the goal of a mission |

- Things can be thrown up to 10 m, where nothing is in the way. Operatives can pick them up again.
- Only one guard goes for each lure. Lookouts and guards of important posts stay where they are, as do guards who are searching.
- Some guards carry items, and chests hold them.

## Getting around

| Route | Who |
|---|---|
| Doors and stairs | Everyone |
| Windows with a frame | Everyone |
| Ladders | Everyone |
| Climbable walls, such as ivy | Operatives who can climb walls |
| Water | Operatives, on the surface only |
| Holes cut in a wire fence | Operatives. Guards never use them, but everyone sees through the fence |

- Clicking a ladder, window or climbable wall always uses it, starting from the end that is the shortest walk away.
- An ordinary move order prefers doors and stairs, however long the walk. It uses another route only when there is no other way. The player therefore decides when to take a risk.
- To cross a river instead of using a bridge, click in the water first, then on the far bank. An order into the water always means swimming there directly.
- A climb cannot be interrupted. A new order is carried out afterwards.
- Swimming operatives cannot crouch, but can pick up things within reach.
- From the sea, ladders lead up to quays and piers. A beach needs no ladder.

## Buildings

A building opens up when the selected operative goes inside: higher storeys and the walls facing the camera disappear. From outside it stays closed, so the player must go in or look through an opening to know what is there. The map and the marks do not show guards inside closed buildings either. Looking up or down a ladder inside a building opens that storey.

## Stealth

- **Vision:** guards see in a cone that walls and closed doors block. The near part sees everyone. The far part misses crouching and swimming operatives. Low walls, tall undergrowth and bushes higher than a man hide crouching operatives. Lower bushes hide nobody.
- **Hearing:** actions make noise with a radius. Running carries 9 m, walking 2.5 m and a whistle 12 m. Crouching is silent. Walls and floors halve these distances.
- **Suspicion:** builds while a guard can see an operative and fades when they cannot. It builds in a quarter of a second up close and in two seconds at the edge of the cone. Alerted guards are three times as quick.
- **Lookouts:** a guard on a tower or a roof watches the ground below. Whoever stands close under the wall is out of sight.
- **Signs:** the cone turns from green to yellow to red. A guard shows "?" in a warning triangle when suspicious and "!" when alerted. The cones on screen are those of the guard under the mouse, or else the nearest to the selected operative, and of every guard who has noticed something.
- **Calling for help:** a guard who recognises an operative shouts, and guards within 15 m come to search.
- **Bodies and the alarm:** see [Combat](#combat).

- **Sound:** every noise that guards react to can be heard, and so can guards out of sight: their footsteps, and what they call. The game is heard from the middle of the screen.

| Guards call | Meaning |
|---|---|
| "Was ist das?" (What is that?) | Suspicious |
| "Halt!" (Stop!) | Recognised an operative |
| "Hilfe!" (Help!) | Found a body |
| "Alarm!" | Raises the alarm. The siren sounds until it ends |

The Japanese guards in Burma have a grunt, a shout, a yell and a whistle instead, until there are good recordings.

- **Empty posts:** a guard who passes the fixed post of a colleague and does not see him goes to look there. Each empty post is noticed once. Guards on a route are not missed.
- **Patrols:** some guards walk in line behind a leader. When he falls, the next man takes the lead.

### Guard behaviour

| State | What the player sees |
|---|---|
| Idle / Patrol | Standing guard or following a route, rifle slung over the shoulder. Some sit by a fire |
| Suspicious | Stops and looks around, rifle in both hands |
| Investigate | Walks to what was seen or heard |
| Alert | Warns others. Raises the alarm if the cause is a dead body |
| Combat | Aims, chases and shoots. Raises the alarm after 4 seconds |
| Search | Checks around the last known position, rifle in both hands |
| Talking | Looks at an operative in uniform. Shows "..." |
| Lured | Fetches cigarettes or wine and enjoys them. Shows "..." |
| Return to patrol | Walks back to the route |
| Held | In the grip of an operative. Notices nothing |
| Down | Unconscious or dead |

## Combat

Being seen should be dangerous but survivable. Silence is the stronger weapon.

- **Takedown:** attacking a guard who does not see the operative kills him silently in 1 second. It cannot be interrupted, but being shot dead frees the guard.
- **Fist fight:** attacking a guard who does see the operative takes three punches and knocks him out. It makes some noise, and a new order ends it.
- **Guards shoot** at up to 9 m, every 1.2 seconds, for 20 of the operative's 100 health. Officers have a submachine gun: 10 health every 0.6 seconds. They only fire at what they can see, so cover stops shots. Other guards hear the shots.
- **Unconscious guards** wake after 60 seconds, or 4 seconds after another guard finds them. They then search for the attacker.
- **Tying up** takes 1.5 seconds. A tied guard stays down until another guard finds him. An unconscious guard must be tied before he can be carried or his uniform taken.
- **Bodies** are noticed only in the near part of a cone. Carrying one is slow, and rules out running, crouching, climbing and swimming.
- **Hiding places** such as haystacks hold two bodies. Guards never find them, and unconscious guards do not wake up there.
- **Alarm:** raised by a guard who finds a dead body, or who has been fighting for 4 seconds. Every guard comes to search, and recognises operatives twice as fast. It ends after 30 seconds without fighting.
- **A dead operative** ends the mission in failure. So does the death of someone who has to be rescued.

## Missions

- Missions have primary and secondary objectives, and conditions for failure and success.
- Objectives describe an outcome, such as "the radio is disabled", not a method.
- The player can save during a mission, except during a climb or an attack. There is one quicksave. Orders are not saved, so operatives stand still after loading.
- Each mission opens with a briefing. Any mission can be chosen there. Winning, losing and pausing all lead to the same menu.

The first mission must be winnable in at least three clearly different ways.

### Mission 1: Operation Nightjar (proposal)

Occupied France, May 1943, in the evening sun. A radio station in a farmhouse reports Allied aircraft, and has to fall silent before tonight's bombers cross the coast. Six guards protect it, and the one inside is an officer. The Green Beret and the Spy go in, and both must reach the boat.

| Objective | Kind |
|---|---|
| Silence the radio station | Primary |
| Reach the boat on the west bank | Primary |
| Steal the radio codes | Optional |
| Finish without raising the alarm | Optional |

| Way to silence it | Where | Drawback |
|---|---|---|
| Smash the radio | Upper floor of the farmhouse | A guard patrols inside. Some noise |
| Cut the antenna cable | Farmhouse roof, by ladder, climbing or hatch | Exposed climb. Silent |
| Wreck the generator | Barn, by door or window | Loud: nearby guards come to look |

The codes are in the locked storeroom. The key is upstairs, but the storeroom also has windows, and the guard in the south carries lock picks.

### Mission 2: Operation Stormlantern (proposal)

Norway, October 1943, under a grey sky. Submarines leave a small harbour under the protection of coastal guns. The Green Beret and the Spy steal the codebook from the submarine pen and leave on a captured patrol boat. Fifteen guards protect the harbour, one of them on a tower and one on the terrace of the command bunker. An officer leads two men on a round through the south gate, past the boat, the west gate and the north yard. A second officer guards the pen.

| Objective | Kind |
|---|---|
| Infiltrate the submarine pen | Primary |
| Obtain the Enigma codebook | Primary |
| Neutralise the coastal artillery | Primary |
| Reach the patrol boat | Primary |
| Finish without raising the alarm | Optional |

| Way in | Who |
|---|---|
| South gate or west gate, on foot or in uniform | Everyone |
| Ivy on the command bunker, up to its terrace | Green Beret |
| From the beach in the south-east through the sea, then up a ladder at the quay, in the pen or at the pier | Everyone |
| Wire fence between the beach and the coastal gun. The guard in the woods has wire cutters | Everyone |
| Back door of the pen, on the side of the woods. It is locked, and the officer of the patrol has the key. Lock picks open it too | Everyone |

| Way to silence the guns | Where | Drawback |
|---|---|---|
| Jam the breech | At the gun, next to the south gate | In view of the quay |
| Wreck the ammunition hoist | Inside the round bunker | Loud |
| Blind the rangefinder | Terrace of the command bunker | A guard stands there |

| Help on the way | Where |
|---|---|
| The horn of a truck calls the guards of the north yard and the inner gate, and the patrol when it is near. Whoever sounds it should wear a uniform, or be quick | Between the trucks |
| Two bottles of wine, for instance for the guard of the north yard, and lock picks | Chest in the round bunker |

### Mission 3: Operation Glass Orchid (proposal)

Burma, February 1944. A Japanese river camp controls the only crossing for miles, and has caught the villager who reported its traffic. The Green Beret and the Spy start in the jungle to the west. They free the informant and leave with them over the rope bridge in the east. Fifteen guards protect the camp, two of them on towers.

| Objective | Kind |
|---|---|
| Tap the camp's communications | Primary |
| Sabotage the river patrol boat | Primary |
| Free the informant from the bamboo cage | Primary |
| Keep the informant alive | Primary |
| Reach the trail beyond the rope bridge | Primary |
| Finish without raising the alarm | Optional |

| Goal | Ways | Drawback |
|---|---|---|
| Communications | Tap the radio | An operator sits in front of it |
| | Tap the telephone line behind the shack | In view of the north tower |
| Patrol boat | Wreck the engine, from the jetty | Some noise |
| | Jam the propeller, from the water | In the open river |
| | Water down the fuel, beside the gate | In the middle of the camp |
| Informant | Unlock the cage with the key from the hut on stilts | An officer stands at the door of the hut. A ladder leads up behind his back |
| | Pick the lock. The guard in the west has lock picks | Takes 6 seconds |
| | Break the lock | Loud |

The informant cannot fight or swim. The strip of undergrowth between the fence and the river leads from the gate to the bridge.

## Levels

Levels are large wartime locations with several buildings, interiors, roofs, multiple entrances, hiding places, hazards and patrols.

## Look

Stylised but believable. The camera looks down from far away through a long lens. Guards, operatives and anything usable must stand out from the ground, so the light is never darker than dusk. Lit windows, lamps over doors and red lights on machines draw the eye to places that matter.

The reference for the look is a harbour under an overcast sky: muddy cobbles with wheel tracks and puddles, streaked concrete, rust, worn paint and wet stone. Nothing looks new, and nothing has one flat colour. The reference for the jungle is a river camp in hazy light: mud with wheel tracks, bamboo and thatch, rusty tin roofs, brown water and dense green all around.

## Interface

| Part of the screen | Contents |
|---|---|
| Bottom left | A card for each operative: portrait, health, stance and items. The selected one has a green frame. Above them, name and stance; next to them, buttons for the menu, all cones, marking everything usable and the camera |
| Top left | What the operative sees through an opening |
| Bottom right | Buttons for crouch, stand, look, backpack and the abilities of the selected operative. An ability without a key explains how it is used |
| Top right | The map, which turns with the camera: operatives green, guards red unless they are inside a closed building, the view as an outline. A click moves the camera there. Below it, the mission time and the objectives |
| Top | Messages, and "ALARM" while there is one |

The pause menu lists the controls. The volume is set in the briefing and the pause menu, and remembered.

## Open questions

- Is the Spy right as the second operative?
- Who are the other four operatives? A proposal: a diver, an explosives expert, a sniper and a driver.
- Are the three proposed missions right?
- Should a mission fail when the person to rescue dies? For now it does.
- What is the final title? "Commandos" is an existing game series, so a public release needs a different name.
