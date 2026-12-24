@abstract
class_name Actor
extends CharacterBody3D
## What operatives and enemies have in common: movement and health. What they do is decided by
## their current state.

const TURN_SPEED := 12.0
const GROUND_STEP: AudioStream = preload("res://assets/audio/footstep_ground.tres")
const WOOD_STEP: AudioStream = preload("res://assets/audio/footstep_wood.tres")
const BODY_FALL: AudioStream = preload("res://assets/audio/body_fall.tres")

@onready var states: StateMachine = $StateMachine
@onready var health: Health = $Health
@onready var model: CharacterModel = $Model
@onready var _agent: NavigationAgent3D = $NavigationAgent3D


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
	if direction:
		# Models face +Z.
		var facing := atan2(direction.x, direction.z)
		rotation.y = lerp_angle(rotation.y, facing, 1.0 - exp(-TURN_SPEED * delta))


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
