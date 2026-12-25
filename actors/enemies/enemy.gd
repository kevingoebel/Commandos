class_name Enemy
extends Actor
## A guard. Its senses are in Perception, and its behaviour in the states.

const WALK_STEP_SECONDS := 0.55
const RUN_STEP_SECONDS := 0.32

@export var data: EnemyData
## Route to patrol. Without one, the guard stands at its starting position.
@export var route: PatrolRoute
## The guard to walk behind. Give both the same route, so this guard can take over the lead.
@export var leader: Enemy
## Permanent and unique within a level. Saved games use it, so never change it after release.
@export var save_id: StringName
## Sits at its post, with something to sit on half a metre behind it. Only for guards without a route.
@export var sits := false
## What is in its pockets.
@export var carries: Array[ItemData] = []
## Whether something tempting can lure it away.
@export var leaves_post := true
## How far below its feet lies the ground this guard watches, for posts on a tower or a roof.
@export var lookout_height := 0.0

## Where the last interesting thing was seen or heard.
var point_of_interest := Vector3.ZERO

## The operative carrying this guard, if any.
var carrier: Operative
var hidden_away := false
## True once another guard has seen this one lying down.
var discovered := false
## True once another guard has noticed that this one is not at his post.
var missed := false
var uniform_taken := false
## Tied up, so it stays down until another guard comes.
var tied := false
## Asleep for good. Nobody can wake him.
var drugged := false

var _destination := Vector3.INF
var _until_step := 0.0

## Guards sound a little different from each other, but always like themselves.
@onready var _voice_pitch := 0.85 + 0.25 * float(hash(save_id) % 100) / 100.0

@onready var perception: Perception = $Perception
@onready var idle_state: EnemyState = $StateMachine/Idle
@onready var patrol_state: PatrolState = $StateMachine/Patrol
@onready var suspicious_state: EnemyState = $StateMachine/Suspicious
@onready var investigate_state: EnemyState = $StateMachine/Investigate
@onready var alert_state: AlertState = $StateMachine/Alert
@onready var combat_state: EnemyState = $StateMachine/Combat
@onready var search_state: EnemyState = $StateMachine/Search
@onready var return_state: EnemyState = $StateMachine/Return
@onready var talking_state: TalkingState = $StateMachine/Talking
@onready var lured_state: LuredState = $StateMachine/Lured
@onready var held_state: EnemyState = $StateMachine/Held
@onready var down_state: DownState = $StateMachine/Down
@onready var inventory: Inventory = $Inventory
@onready var interaction: EnemyInteraction = $Model/Interaction
@onready var _indicator: Label3D = $Indicator
@onready var _sign: Sprite3D = $Indicator/Sign
@onready var _home := global_transform


func _ready() -> void:
	super()
	model.show_model(data.model, get_index())
	perception.data = data
	perception.heard_noise.connect(_on_heard_noise)
	perception.saw_body.connect(_on_saw_body)
	perception.saw_lure.connect(_on_saw_lure)
	perception.missed_guard.connect(_on_missed_guard)
	inventory.title = data.display_name
	inventory.items.assign(carries)
	health.hurt.connect(_on_hurt)
	health.went_down.connect(func() -> void: states.change_to(down_state))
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
func follow_path(speed: float, delta: float, stops := true) -> void:
	var direction := path_direction()
	walk(direction, eased(speed, direction, delta, stops), delta)
	face(direction, delta)
	_until_step -= delta
	if direction and _until_step <= 0.0:
		_until_step = RUN_STEP_SECONDS if speed > data.walk_speed else WALK_STEP_SECONDS
		play_footstep(15.0)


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
	if guard_ahead():
		return guard_ahead().global_position
	return patrol_state.current_point().global_position if route else _home.origin


## The next guard still standing in the line this one walks in, or null for whoever leads it.
func guard_ahead() -> Enemy:
	var ahead := leader
	while ahead and ahead.is_down():
		ahead = ahead.leader
	return ahead


func duty_direction() -> Vector3:
	return _home.basis.z


## True when this guard currently sees the operative, so they cannot be taken by surprise.
func is_watching(operative: Operative) -> bool:
	return perception.target == operative


## True when a disguise keeps this guard from recognising the operative.
func is_fooled_by(operative: Operative) -> bool:
	return operative.abilities.get_children().any(
			func(ability: Ability) -> bool: return ability.fools(operative, self))


func talk_to(operative: Operative) -> void:
	talking_state.partner = operative
	states.change_to(talking_state)


## What a good look at the guard tells.
func description() -> String:
	return "%s with a %s. %s%s" % [data.display_name, data.weapon.display_name.to_lower(),
			"Knows the faces of his men. " if data.rank else "",
			"Might leave the post for something tempting." if can_be_lured() else "Will not leave the post."]


## Nobody climbs down from a tower for a cigarette.
func can_be_lured() -> bool:
	return leaves_post and lookout_height == 0.0


func lose_uniform() -> void:
	uniform_taken = true
	model.undress()


func shoot(operative: Operative) -> void:
	var muzzle := perception.global_position
	var aim := perception.visible_point(operative)
	# The operative may have reached cover since the last look.
	if aim == Vector3.INF:
		return
	Tracer.spawn(get_parent(), muzzle, aim)
	Events.noise_made.emit(muzzle, data.weapon.noise)
	Sound.play(self, data.weapon.sound, 80.0)
	model.replay(&"shoot")
	operative.health.take_damage(data.weapon.damage, global_position)


## Sends every guard in the level to the point.
func raise_alarm(point: Vector3) -> void:
	var alarm: Alarm = get_tree().get_first_node_in_group("alarm")
	if alarm:
		if not alarm.active:
			_say(data.alarm_voice)
		alarm.raise(point)


func hide_away() -> void:
	hidden_away = true
	model.visible = false
	remove_from_group("bodies")


func save_state() -> Dictionary:
	var state := states.current as EnemyState
	var body := alert_state.found_body
	return {
		"position": global_position,
		"rotation": rotation.y,
		"health": health.current,
		"condition": health.condition,
		"state": state.name,
		"elapsed": state.elapsed,
		"point_of_interest": point_of_interest,
		"suspicion": perception.suspicion,
		"patrol_index": patrol_state.index,
		"wakes_in": down_state.wakes_in,
		"discovered": discovered,
		"missed": missed,
		"uniform_taken": uniform_taken,
		"tied": tied,
		"drugged": drugged,
		"items": inventory.save_state(),
		"found_body": body.save_id if body else &"",
	}


func load_state(state: Dictionary, nodes: Dictionary[StringName, Node]) -> void:
	global_position = state["position"]
	rotation.y = state["rotation"]
	reset_physics_interpolation()
	patrol_state.index = state["patrol_index"]
	point_of_interest = state["point_of_interest"]
	discovered = state["discovered"]
	missed = state.get("missed", false)
	if state["uniform_taken"]:
		lose_uniform()
	tied = state["tied"]
	drugged = state.get("drugged", false)
	inventory.load_state(state["items"])
	alert_state.found_body = nodes.get(state["found_body"])
	health.restore(state["health"], state["condition"])
	if is_down():
		down_state.wakes_in = state["wakes_in"]
		model.play(&"down", 1.0, 0.0)
		return
	states.change_to(states.get_node(NodePath(state["state"])) as EnemyState)
	(states.current as EnemyState).elapsed = state["elapsed"]
	perception.suspicion = state["suspicion"]


func _on_heard_noise(point: Vector3) -> void:
	(states.current as EnemyState).hear(point)


func _on_saw_body(body: Enemy) -> void:
	if (states.current as EnemyState).is_hostile():
		return
	body.discovered = true
	if body.uniform_taken:
		Events.uniform_missed.emit(body.data)
	point_of_interest = body.global_position
	alert_state.found_body = body
	states.change_to(alert_state)


func _on_missed_guard(colleague: Enemy) -> void:
	if states.current in [idle_state, patrol_state, return_state]:
		colleague.missed = true
		point_of_interest = colleague.duty_point()
		states.change_to(suspicious_state)


func _on_saw_lure(lure: Pickup) -> void:
	if can_be_lured() and states.current in [idle_state, patrol_state, return_state]:
		lure.wanted_by = self
		lured_state.lure = lure
		states.change_to(lured_state)


func _on_hurt(from: Vector3) -> void:
	point_of_interest = from
	if not (states.current as EnemyState).is_hostile():
		states.change_to(alert_state)


func _on_guard_shouted(guard: Enemy, point: Vector3) -> void:
	if guard != self and guard.global_position.distance_to(global_position) <= data.shout_range:
		(states.current as EnemyState).warn(point)


func _on_state_changed() -> void:
	var state := states.current as EnemyState
	_indicator.text = state.indicator()
	if state == suspicious_state:
		_say(data.asking_voice)
	elif state == alert_state:
		_say(data.help_voice if alert_state.found_body else data.halt_voice)
	_indicator.modulate = Color(1.0, 0.16, 0.08) if state.is_hostile() else Color(1.0, 0.85, 0.2)
	# A triangle around single signs, not around the dots of a conversation.
	_sign.visible = _indicator.text.length() == 1
	_sign.modulate = _indicator.modulate


func _say(words: AudioStream) -> void:
	Sound.play(self, words, 45.0, _voice_pitch)
