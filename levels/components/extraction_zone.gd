class_name ExtractionZone
extends Node3D
## Where operatives leave the level. The fact is true while every operative is here.

@export var radius := 3.0
@export var fact := &"escaped"


func _physics_process(_delta: float) -> void:
	var team := get_tree().get_nodes_in_group("operatives")
	MissionManager.set_fact(fact, not team.is_empty() and team.all(_is_inside))


func _is_inside(operative: Operative) -> bool:
	return operative.global_position.distance_to(global_position) <= radius
