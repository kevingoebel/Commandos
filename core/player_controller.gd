class_name PlayerController
extends Node
## Turns player input into orders for the selected operative.

signal selection_changed(operative: Operative)

const PICK_DISTANCE := 500.0
const MAX_OPERATIVES := 6

@export var camera: TacticalCamera
@export_flags_3d_physics var pick_mask := 0b11

var selected: Operative


func _ready() -> void:
	select_index(0)
	if selected:
		camera.focus_on(selected.global_position)


func select(operative: Operative) -> void:
	if operative == selected:
		return
	if selected:
		selected.show_selected(false)
	selected = operative
	selected.show_selected(true)
	selection_changed.emit(selected)


## Selects by position in the scene tree, so key 1 is the first operative in the level.
func select_index(index: int) -> void:
	var operatives := get_tree().get_nodes_in_group("operatives")
	if index < operatives.size():
		select(operatives[index] as Operative)


func _unhandled_input(event: InputEvent) -> void:
	for i in MAX_OPERATIVES:
		if event.is_action_pressed("select_operative_%d" % (i + 1)):
			select_index(i)
	if not selected:
		return
	if event.is_action_pressed("toggle_crouch"):
		selected.crouching = not selected.crouching
	elif event.is_action_pressed("camera_focus"):
		camera.focus_on(selected.global_position)
	elif event is InputEventMouseButton and event.is_action_pressed("order"):
		var click := event as InputEventMouseButton
		_order_at(click.position, click.double_click)


func _order_at(screen_position: Vector2, run: bool) -> void:
	var from := camera.project_ray_origin(screen_position)
	var to := from + camera.project_ray_normal(screen_position) * PICK_DISTANCE
	var hit := camera.get_world_3d().direct_space_state.intersect_ray(
			PhysicsRayQueryParameters3D.create(from, to, pick_mask))
	if hit.is_empty():
		return
	if hit["collider"] is Operative:
		select(hit["collider"] as Operative)
	else:
		selected.order_move(hit["position"], run)
