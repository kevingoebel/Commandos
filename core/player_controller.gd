class_name PlayerController
extends Node
## Turns player input into orders for the selected operative.

signal selection_changed(operative: Operative)
signal all_operatives_down

const PICK_DISTANCE := 500.0
const MAX_OPERATIVES := 6

@export var camera: TacticalCamera
@export_flags_3d_physics var pick_mask := 0b1001011

var selected: Operative
## The object under the mouse, if it can be used.
var hovered: Interactable

var _vision_cones_shown := true


func _ready() -> void:
	for operative: Operative in get_tree().get_nodes_in_group("operatives"):
		operative.health.went_down.connect(_on_operative_down)
	select_index(0)
	if selected:
		camera.focus_on(selected.global_position)


func _process(_delta: float) -> void:
	if get_viewport().gui_get_hovered_control():
		hovered = null
	else:
		_hover(get_viewport().get_mouse_position())


func _hover(screen_position: Vector2) -> void:
	hovered = _pick(screen_position).get("collider") as Interactable


func select(operative: Operative) -> void:
	if operative == selected or operative.is_down():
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
	if event.is_action_pressed("toggle_vision_cones"):
		_show_vision_cones(not _vision_cones_shown)
	for i in MAX_OPERATIVES:
		if event.is_action_pressed("select_operative_%d" % (i + 1)):
			select_index(i)
	if not selected:
		return
	if selected.is_down():
		# Only possible when nobody is left.
		if event.is_action_pressed("restart"):
			get_tree().reload_current_scene()
		return
	for ability: Ability in selected.abilities.get_children():
		if ability.input_action and event.is_action_pressed(ability.input_action):
			ability.activate(selected)
	if event.is_action_pressed("toggle_crouch"):
		selected.toggle_crouch()
	elif event.is_action_pressed("drop_body"):
		selected.put_down()
	elif event.is_action_pressed("camera_focus"):
		camera.focus_on(selected.global_position)
	elif event is InputEventMouseButton and event.is_action_pressed("order"):
		var click := event as InputEventMouseButton
		_order_at(click.position, click.double_click)


func _on_operative_down() -> void:
	if not selected.is_down():
		return
	for operative: Operative in get_tree().get_nodes_in_group("operatives"):
		if not operative.is_down():
			select(operative)
			return
	all_operatives_down.emit()


func _show_vision_cones(shown: bool) -> void:
	_vision_cones_shown = shown
	for cone: VisionCone in get_tree().get_nodes_in_group("vision_cones"):
		cone.visible = shown


func _pick(screen_position: Vector2) -> Dictionary:
	var from := camera.project_ray_origin(screen_position)
	var to := from + camera.project_ray_normal(screen_position) * PICK_DISTANCE
	return VisibleRay.cast(camera.get_world_3d(), from, to, pick_mask)


func _order_at(screen_position: Vector2, run: bool) -> void:
	var hit := _pick(screen_position)
	if hit.is_empty():
		return
	if hit["collider"] is Operative:
		select(hit["collider"] as Operative)
	elif hit["collider"] is Interactable:
		selected.order_interact(hit["collider"] as Interactable, run)
	else:
		selected.order_move(hit["position"], run)
