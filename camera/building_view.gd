class_name BuildingView
extends Node
## Opens up the building the selected operative is in, so the player can see inside.

@export var camera: TacticalCamera
@export var player_controller: PlayerController


func _process(_delta: float) -> void:
	if not player_controller.selected:
		return
	var viewer := player_controller.selected.global_position
	var to_camera := Vector3(camera.basis.z.x, 0.0, camera.basis.z.z).normalized()
	var buildings := get_tree().get_nodes_in_group("buildings")
	for building: Building in buildings:
		building.update_view(viewer, to_camera)
	for operative: Operative in get_tree().get_nodes_in_group("operatives"):
		operative.visible = not buildings.any(
				func(building: Building) -> bool: return building.hides(operative.global_position))
