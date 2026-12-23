class_name Enemy
extends Actor
## A guard. Its senses are in Perception, and its behaviour in the states.

@export var data: EnemyData
## Route to patrol. Without one, the guard stands at its starting position.
@export var route: PatrolRoute

## Where the last interesting thing was seen or heard.
var point_of_interest := Vector3.ZERO

var _destination := Vector3.INF

@onready var perception: Perception = $Perception
@onready var idle_state: EnemyState = $StateMachine/Idle
@onready var patrol_state: PatrolState = $StateMachine/Patrol
@onready var suspicious_state: EnemyState = $StateMachine/Suspicious
@onready var investigate_state: EnemyState = $StateMachine/Investigate
@onready var alert_state: EnemyState = $StateMachine/Alert
@onready var combat_state: EnemyState = $StateMachine/Combat
@onready var search_state: EnemyState = $StateMachine/Search
@onready var return_state: EnemyState = $StateMachine/Return
@onready var _indicator: Label3D = $Indicator
@onready var _home := global_transform


func _ready() -> void:
	super()
	perception.data = data
	perception.heard_noise.connect(_on_heard_noise)
	states.changed.connect(_on_state_changed)
	Events.guard_shouted.connect(_on_guard_shouted)
	if route:
		states.change_to(patrol_state)


## Heads for a point. Asking again for nearly the same point costs nothing.
func go_to(destination: Vector3) -> void:
	# The navigation map is empty during the first frames of a level.
	if NavigationServer3D.map_get_iteration_id(_agent.get_navigation_map()) == 0:
		return
	if _destination.distance_to(destination) > 0.5:
		_destination = destination
		_agent.target_position = destination


## True at the destination, or at the closest point that can be reached.
func has_arrived() -> bool:
	return _destination != Vector3.INF and _agent.is_navigation_finished()


## Follows the path and looks where it is going.
func follow_path(speed: float, delta: float) -> void:
	var direction := path_direction()
	walk(direction, speed, delta)
	face(direction, delta)


func stand_still(delta: float) -> void:
	walk(Vector3.ZERO, 0.0, delta)


func face_point(point: Vector3, delta: float) -> void:
	var direction := point - global_position
	direction.y = 0.0
	face(direction.normalized(), delta)


## The state for a guard with nothing to worry about.
func duty_state() -> EnemyState:
	return patrol_state if route else idle_state


## Where the guard belongs when nothing is wrong.
func duty_point() -> Vector3:
	return patrol_state.current_point().global_position if route else _home.origin


func duty_direction() -> Vector3:
	return _home.basis.z


func _on_heard_noise(point: Vector3) -> void:
	(states.current as EnemyState).hear(point)


func _on_guard_shouted(guard: Enemy, point: Vector3) -> void:
	if guard != self and guard.global_position.distance_to(global_position) <= data.shout_range:
		(states.current as EnemyState).warn(point)


func _on_state_changed() -> void:
	var state := states.current as EnemyState
	_indicator.text = state.indicator()
	_indicator.modulate = Color.RED if state.is_hostile() else Color.YELLOW
