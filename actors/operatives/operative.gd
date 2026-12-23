class_name Operative
extends CharacterBody3D
## A playable character. Carries out orders and never reads input itself.

signal crouching_changed(crouching: bool)
signal searching_changed
## A short message for the player, such as "The door is locked."
signal notice(text: String)

const STANDING_HEIGHT := 1.8
const CROUCHING_HEIGHT := 1.1
const TURN_SPEED := 12.0
## How far an operative can reach, measured from the chest.
const REACH := 1.5
const CHEST_HEIGHT := 1.0
const WORLD_LAYER := 1

@export var data: CharacterData

var crouching := false:
	set(value):
		if crouching == value:
			return
		crouching = value
		_update_height()
		crouching_changed.emit(crouching)

var running := false

## The container being searched. Moving away ends the search.
var searching: ItemContainer:
	set(value):
		if searching == value:
			return
		searching = value
		searching_changed.emit()

var _target: Interactable

@onready var inventory: Inventory = $Inventory
@onready var _agent: NavigationAgent3D = $NavigationAgent3D
@onready var _collision: CollisionShape3D = $CollisionShape3D
@onready var _model: Node3D = $Model
@onready var _selection_ring: Node3D = $SelectionRing


func _ready() -> void:
	inventory.capacity = data.inventory_slots
	_agent.link_reached.connect(_on_link_reached)


## Walks or runs to the closest reachable point. Running makes a crouching operative stand up.
func order_move(destination: Vector3, run := false) -> void:
	_target = null
	_move_to(destination, run)


## Goes to the object and uses it as soon as it is within reach.
func order_interact(target: Interactable, run := false) -> void:
	_move_to(target.global_position, run)
	_target = target


func _move_to(destination: Vector3, run: bool) -> void:
	searching = null
	if run:
		crouching = false
	running = run
	_agent.target_position = destination


func show_selected(selected: bool) -> void:
	_selection_ring.visible = selected


func _physics_process(delta: float) -> void:
	_update_interaction()

	var direction := Vector3.ZERO
	if not _agent.is_navigation_finished():
		direction = _agent.get_next_path_position() - global_position
		direction.y = 0.0
		direction = direction.normalized()

	var speed := _current_speed()
	velocity.x = direction.x * speed
	velocity.z = direction.z * speed
	if not is_on_floor():
		velocity += get_gravity() * delta
	move_and_slide()

	if direction:
		# Models face +Z.
		var facing := atan2(direction.x, direction.z)
		rotation.y = lerp_angle(rotation.y, facing, 1.0 - exp(-TURN_SPEED * delta))


func _update_interaction() -> void:
	# Someone else may have taken the item in the meantime.
	if not is_instance_valid(_target):
		_target = null
		return
	if _can_reach(_target):
		var target := _target
		order_move(global_position)
		target.interact(self)
	elif _agent.is_navigation_finished():
		_target = null
		notice.emit("I can't reach that.")


func _can_reach(target: Interactable) -> bool:
	var chest := global_position + Vector3.UP * CHEST_HEIGHT
	if chest.distance_to(target.focus_point()) > REACH:
		return false
	# Walls and floors block reaching, but the object itself does not.
	var query := PhysicsRayQueryParameters3D.create(
			chest, target.focus_point(), WORLD_LAYER, [target.get_rid()])
	return get_world_3d().direct_space_state.intersect_ray(query).is_empty()


func _on_link_reached(details: Dictionary) -> void:
	var door := (details["owner"] as Node).get_parent() as Door
	if door:
		door.set_open(true)


func _current_speed() -> float:
	if crouching:
		return data.crouch_speed
	return data.run_speed if running else data.walk_speed


func _update_height() -> void:
	var height := CROUCHING_HEIGHT if crouching else STANDING_HEIGHT
	(_collision.shape as CapsuleShape3D).height = height
	_collision.position.y = height / 2.0
	_model.scale.y = height / STANDING_HEIGHT
