class_name MissionData
extends Resource
## Everything about one mission except the level itself.

@export var title := ""
@export_multiline var briefing := ""
@export_file("*.tscn") var level := ""
## Area the camera may move in, on the X and Z axes.
@export var camera_bounds := Rect2(-20.0, -20.0, 40.0, 40.0)
## The level from above, with north at the top, and the area it shows on the X and Z axes.
@export var map: Texture2D
@export var map_area := Rect2(-50.0, -50.0, 100.0, 100.0)
## Shown behind the briefing.
@export var picture: Texture2D
@export var objectives: Array[ObjectiveData] = []
## The mission after this one, if any.
@export_file("*.tres") var next_mission := ""
