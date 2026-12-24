extends Node
## Opens the benchmark scene with the camera, the characters and the screen of the real game.
## Run play.tscn with F6 in the editor, or: godot --path . res://levels/benchmark/play.tscn


func _ready() -> void:
	MissionManager.mission = load("res://levels/benchmark/benchmark.tres")
	MissionManager.play.call_deferred()
