extends Node
## Opens a level that is not part of the game with the camera, the characters and the screen of the
## real game. Run its scene with F6 in the editor, or: godot --path . <the scene>

@export_file("*.tres") var mission := ""


func _ready() -> void:
	MissionManager.mission = load(mission)
	MissionManager.play.call_deferred()
