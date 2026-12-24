# Commandos (working title)

A 3D real-time tactical stealth game set in World War II, inspired by Commandos 2: Men of Courage.

**Status:** ready to playtest are three missions for a Green Beret and a Spy: silencing a radio station in France, stealing a codebook from a submarine base in Norway, and freeing an informant from a river camp in Burma. See the [roadmap](docs/DEVELOPMENT_ROADMAP.md).

## Requirements

- Godot 4.8 (standard build, not .NET)
- Git with Git LFS, which stores models, textures and audio
- Blender 5.3, only for changing models with the scripts in `art_source/`

## Open and run

Import `project.godot` in the Godot project manager, then press F5. The controls are shown on screen and listed in the [game design](docs/GAME_DESIGN.md#controls).

## Run the tests

From the project folder, using the Godot console executable:

```
godot --headless --fixed-fps 60 --path . --script res://tests/run_tests.gd
```

Add `-- combat house` to run only the test files with those words in their names.

`--fixed-fps 60` runs game time as fast as the computer allows. The exit code is 0 when everything passes and 1 otherwise. On a fresh clone, run `godot --headless --path . --import` once first. That first import reports that the interface theme cannot be loaded, because its pictures and fonts are imported at the same time. The message does not come back.

To add a test, create `tests/test_<topic>.gd` that extends `Node`, with methods whose names start with `test_`. Use plain `assert()`. Any logged error fails the test.

## Documentation

| Document | Contents |
|---|---|
| [Game design](docs/GAME_DESIGN.md) | What the player does, and the rules of the game |
| [Technical architecture](docs/TECHNICAL_ARCHITECTURE.md) | Structure, systems and recorded decisions |
| [Reference analysis](docs/REFERENCE_ANALYSIS.md) | What Commandos 2 does, and what this game takes from it |
| [Asset catalogue](docs/ASSET_CATALOGUE.md) | Every generated model and its numbers |
| [Development roadmap](docs/DEVELOPMENT_ROADMAP.md) | Phases and what "done" means for each |
| [Asset guidelines](docs/ASSET_GUIDELINES.md) | Getting models, textures and audio into the game |
| [Credits](docs/CREDITS.md) | Where sounds and textures come from, and their licences |
