class_name BuildingView
extends Node
## Opens up the building the selected operative is in, so the player can see inside.

@export var camera: TacticalCamera
@export var player_controller: PlayerController


func _process(_delta: float) -> void:
	if not player_controller.selected:
		return
	var operative := player_controller.selected
	var viewer := operative.global_position
	# Looking up or down inside a building opens the storey that is being looked at.
	if operative.peeking and Building.is_built_up(get_tree(), viewer) \
			and Building.is_built_up(get_tree(), operative.peek_eye.origin):
		viewer = operative.peek_eye.origin
	var to_camera := Vector3(camera.basis.z.x, 0.0, camera.basis.z.z).normalized()
	var buildings := get_tree().get_nodes_in_group("buildings")
	for building: Building in buildings:
		building.update_view(viewer, to_camera)
	for actor: Actor in get_tree().get_nodes_in_group("actors"):
		actor.visible = not buildings.any(
				func(building: Building) -> bool: return building.hides(actor.global_position))
