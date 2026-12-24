@abstract
class_name Actor
extends CharacterBody3D
## What operatives and enemies have in common: movement and health. What they do is decided by
## their current state.

## How quickly a turn follows the wanted direction, and its limits in radians per second.
const TURN_SPEED := 12.0
const TURN_LIMIT_MOVING := 9.0
const TURN_LIMIT_STANDING := 5.0
## Metres per second, every second.
const ACCELERATION := 12.0
const BRAKING := 6.0
## People stop when their path is done, this far from its end.
const STOPPING_DISTANCE := 0.2
const SLOWEST := 0.8
const GROUND_STEP: AudioStream = preload("res://assets/audio/footstep_ground.tres")
const WOOD_STEP: AudioStream = preload("res://assets/audio/footstep_wood.tres")
const BODY_FALL: AudioStream = preload("res://assets/audio/body_fall.tres")

@onready var states: StateMachine = $StateMachine
@onready var health: Health = $Health
@onready var model: CharacterModel = $Model
@onready var _agent: NavigationAgent3D = $NavigationAgent3D

## Radians per second.
var _turning := 0.0


func _ready() -> void:
	_agent.link_reached.connect(_on_link_reached)
	health.went_down.connect(func() -> void: Sound.play(self, BODY_FALL, 20.0))


## Horizontal direction to the next point of the path, or zero at the destination.
func path_direction() -> Vector3:
	if _agent.is_navigation_finished():
		return Vector3.ZERO
	var direction := _agent.get_next_path_position() - global_position
	direction.y = 0.0
	return direction.normalized()


func face(direction: Vector3, delta: float) -> void:
	_turning = 0.0
	if direction:
		# Models face +Z.
		var left := angle_difference(rotation.y, atan2(direction.x, direction.z))
		var limit := TURN_LIMIT_MOVING if ground_velocity() > 0.1 else TURN_LIMIT_STANDING
		_turning = clampf(left * (1.0 - exp(-TURN_SPEED * delta)) / delta, -limit, limit)
		rotation.y += _turning * delta


func is_turning() -> bool:
	return absf(_turning) > 1.0


## The speed right now of someone who wants to go this fast. Nobody starts at full speed, walks
## sideways or stops at once.
func eased(speed: float, direction: Vector3, delta: float, stops := true) -> float:
	speed *= clampf(global_basis.z.dot(direction), 0.3, 1.0)
	speed = move_toward(ground_velocity(), speed, ACCELERATION * delta)
	if stops:
		var left := maxf(_agent.distance_to_target() - STOPPING_DISTANCE, 0.0)
		speed = minf(speed, maxf(sqrt(2.0 * BRAKING * left), SLOWEST))
	return speed


## Moves over the ground. A zero direction means standing still.
func walk(direction: Vector3, speed: float, delta: float) -> void:
	velocity.x = direction.x * speed
	velocity.z = direction.z * speed
	if not is_on_floor():
		velocity += get_gravity() * delta
	move_and_slide()


func play_footstep(reach: float) -> void:
	var is_inside := Building.is_built_up(get_tree(), global_position)
	Sound.play(self, WOOD_STEP if is_inside else GROUND_STEP, reach)


func is_down() -> bool:
	return health.condition != Health.Condition.ACTIVE


func ground_velocity() -> float:
	return Vector2(velocity.x, velocity.z).length()


func _on_link_reached(details: Dictionary) -> void:
	var door := (details["owner"] as Node).get_parent() as Door
	if door:
		door.set_open(true)


func _process(_delta: float) -> void:
	states.current.animate(model)
