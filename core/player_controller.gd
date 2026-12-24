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

## The guard whose view is shown: the last one the player pointed at.
var watched: Enemy
var _all_vision_cones := false


func _ready() -> void:
	for operative: Operative in get_tree().get_nodes_in_group("operatives"):
		_watch_over(operative)
	Events.operative_joined.connect(_watch_over)
	select_index(0)
	if selected:
		camera.focus_on(selected.global_position)
		watched = _nearest_guard(selected.global_position)


func _process(_delta: float) -> void:
	if get_viewport().gui_get_hovered_control():
		hovered = null
	else:
		_hover(get_viewport().get_mouse_position())
	_update_vision_cones()


func _hover(screen_position: Vector2) -> void:
	hovered = _pick(screen_position).get("collider") as Interactable
	if hovered is EnemyInteraction:
		watched = hovered.owner


func _watch_over(operative: Operative) -> void:
	operative.health.went_down.connect(_on_operative_down)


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
		toggle_vision_cones()
	for i in MAX_OPERATIVES:
		if event.is_action_pressed("select_operative_%d" % (i + 1)):
			select_index(i)
	if not selected:
		return
	# Only possible when nobody is left.
	if selected.is_down():
		return
	for ability: Ability in selected.abilities.get_children():
		if ability.input_action and event.is_action_pressed(ability.input_action):
			ability.activate(selected)
	if event.is_action_pressed("toggle_crouch"):
		selected.toggle_crouch()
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


## Shows what every guard sees, or only the one being watched and those who are on to someone.
func toggle_vision_cones() -> void:
	_all_vision_cones = not _all_vision_cones


func _update_vision_cones() -> void:
	for cone: VisionCone in get_tree().get_nodes_in_group("vision_cones"):
		cone.visible = _all_vision_cones or cone.enemy == watched or cone.is_important()


func _nearest_guard(point: Vector3) -> Enemy:
	var nearest: Enemy = null
	for guard: Enemy in get_tree().get_nodes_in_group("enemies"):
		if nearest == null or guard.global_position.distance_to(point) < nearest.global_position.distance_to(point):
			nearest = guard
	return nearest


func _pick(screen_position: Vector2) -> Dictionary:
	var from := camera.project_ray_origin(screen_position)
	var to := from + camera.project_ray_normal(screen_position) * PICK_DISTANCE
	return VisibleRay.cast(camera.get_world_3d(), from, to, pick_mask)


func _order_at(screen_position: Vector2, run: bool) -> void:
	var hit := _pick(screen_position)
	if hit.is_empty():
		return
	if (hit["collider"] as Node).is_in_group(Operative.TEAM):
		select(hit["collider"] as Operative)
	elif hit["collider"] is Interactable:
		selected.order_interact(hit["collider"] as Interactable, run)
	else:
		selected.order_move(hit["position"], run)
