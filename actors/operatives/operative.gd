class_name Operative
extends CharacterBody3D
## A playable character. Carries out orders and never reads input itself.

signal crouching_changed(crouching: bool)

const STANDING_HEIGHT := 1.8
const CROUCHING_HEIGHT := 1.1
const TURN_SPEED := 12.0

@export var data: CharacterData

var crouching := false:
	set(value):
		if crouching == value:
			return
		crouching = value
		_update_height()
		crouching_changed.emit(crouching)

var running := false

@onready var _agent: NavigationAgent3D = $NavigationAgent3D
@onready var _collision: CollisionShape3D = $CollisionShape3D
@onready var _model: Node3D = $Model
@onready var _selection_ring: Node3D = $SelectionRing


## Walks or runs to the closest reachable point. Running makes a crouching operative stand up.
func order_move(destination: Vector3, run := false) -> void:
	if run:
		crouching = false
	running = run
	_agent.target_position = destination


func show_selected(selected: bool) -> void:
	_selection_ring.visible = selected


func _physics_process(delta: float) -> void:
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


func _current_speed() -> float:
	if crouching:
		return data.crouch_speed
	return data.run_speed if running else data.walk_speed


func _update_height() -> void:
	var height := CROUCHING_HEIGHT if crouching else STANDING_HEIGHT
	(_collision.shape as CapsuleShape3D).height = height
	_collision.position.y = height / 2.0
	_model.scale.y = height / STANDING_HEIGHT
