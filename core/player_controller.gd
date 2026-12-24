class_name PlayerController
extends Node
## Turns player input into orders for the selected operative.

signal selection_changed(operative: Operative)
signal all_operatives_down

const PICK_DISTANCE := 500.0
const MAX_OPERATIVES := 6
const MARKER_RADIUS := 0.8

@export var camera: TacticalCamera
@export_flags_3d_physics var pick_mask := 0b1001011

var selected: Operative
## The object under the mouse, if it can be used.
var hovered: Interactable

## The guard whose view is shown: the last one the player pointed at.
var watched: Enemy
## What the next click does instead of an order, such as "Throw wine". Empty when it is an order.
var target_text := ""

var _all_vision_cones := false
var _on_target: Callable

@onready var marker: WatchMarker = $WatchMarker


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
	var collider: Object = _pick(screen_position).get("collider")
	var colleague := collider as Operative
	hovered = colleague.exchange if _is_colleague(colleague) else collider as Interactable
	if hovered is EnemyInteraction:
		watched = hovered.owner


func _watch_over(operative: Operative) -> void:
	operative.health.went_down.connect(_on_operative_down)
	operative.peeking_changed.connect(func() -> void:
		if operative.peeking:
			watched = _nearest_guard(operative.peek_eye.origin))


func select(operative: Operative) -> void:
	if operative == selected or operative.is_down():
		return
	if selected:
		selected.show_selected(false)
	cancel_target()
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
	if event.is_action_pressed("look"):
		_on_look_pressed(event as InputEventMouseButton)
	elif event.is_action_pressed("toggle_crouch"):
		selected.toggle_crouch()
	elif event.is_action_pressed("camera_focus"):
		camera.focus_on(selected.global_position)
	elif event is InputEventMouseButton and event.is_action_pressed("order"):
		var click := event as InputEventMouseButton
		if target_text:
			var act := _on_target
			cancel_target()
			act.call(click.position)
		else:
			_order_at(click.position, click.double_click)


## Lets the next click choose a target. The action receives its place on the screen.
func choose_target(text: String, action: Callable) -> void:
	target_text = text
	_on_target = action


func cancel_target() -> void:
	target_text = ""


## Remedies work at once, and things guards like can be thrown.
func use_item(item: ItemData) -> void:
	if item.heals:
		selected.use_remedy(item)
	else:
		choose_target("Throw %s" % item.display_name.to_lower(), func(at: Vector2) -> void:
			var hit := _pick(at)
			if hit:
				selected.throw(item, hit["position"]))


## The mouse button looks at once, and the key waits for a click. Both also cancel.
func _on_look_pressed(click: InputEventMouseButton) -> void:
	if target_text:
		cancel_target()
	elif selected.peeking:
		selected.peeking = false
	elif click:
		_look_at(click.position)
	else:
		choose_target("Look at", _look_at)


## Looks through openings, at guards, into the pockets of the fallen and the backpacks of
## colleagues. On anything else it leaves a mark that shows who sees that place.
func _look_at(screen_position: Vector2) -> void:
	_hover(screen_position)
	var hit := _pick(screen_position)
	if hovered and hovered.look_prompt(selected):
		selected.order_look(hovered)
	elif hovered is EnemyInteraction:
		selected.notice.emit((hovered as EnemyInteraction).enemy.description())
	elif marker.visible and hit and marker.global_position.distance_to(hit["position"]) < MARKER_RADIUS:
		marker.remove()
	elif hit:
		marker.place(hit["position"])
		selected.notice.emit(marker.description())


func _is_colleague(operative: Operative) -> bool:
	return operative != null and operative != selected and operative.is_in_group(Operative.TEAM)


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
		cone.visible = _all_vision_cones or cone.enemy == watched or cone.is_important() \
				or cone.enemy in marker.watchers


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
