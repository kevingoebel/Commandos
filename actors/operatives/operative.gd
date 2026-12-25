class_name Operative
extends Actor
## A playable character. Carries out orders and never reads input itself.
## How it moves is decided by its current state.

signal stance_changed
signal searching_changed
signal peeking_changed
## A short message for the player, such as "The door is locked."
signal notice(text: String)

const STANDING_HEIGHT := 1.8
const CROUCHING_HEIGHT := 1.1
const CHEST_HEIGHT := 1.0
const WORLD_LAYER := 1
## Navigation layers that need no climbing or swimming: walk and door.
const WALKING_LAYERS := 0b11
const SWIM_LAYER := 0b10000
const CARRYING_SPEED_FACTOR := 0.7
const PEEKING_HEIGHT := 1.5
const THROWING_DISTANCE := 10.0
## The owner of what is being searched may walk away, or be carried off.
const SEARCHING_DISTANCE := 3.5
const RUSTLE: AudioStream = preload("res://assets/audio/rustle.tres")

const TEAM := &"operatives"

@export var data: CharacterData
## For someone who has to be rescued: joins the team when this fact becomes true. Until then nobody
## can give them orders, and guards leave them alone.
@export var joins_on: StringName

var crouching := false:
	set(value):
		if crouching == value:
			return
		crouching = value
		set_pose(standing_height(), 0.0)
		stance_changed.emit()

var running := false

## What is being searched: a container, a body or the backpack of a colleague. Moving away ends it.
var searching: Inventory:
	set(value):
		if searching == value:
			return
		searching = value
		searching_changed.emit()

## True while looking through an opening. Moving away ends it.
var peeking := false:
	set(value):
		if peeking == value:
			return
		peeking = value
		peeking_changed.emit()

## Where the eyes are while peeking, on the other side of the opening. -Z is straight ahead.
var peek_eye: Transform3D

var save_id: StringName:
	get:
		return data.id

## Shown instead of standing still, such as talking.
var gesture := &"idle"

## The guard on this operative's shoulders, if any.
var carrying: Enemy

var _target: Interactable
var _target_point := Vector3.ZERO
var _looks_at_target := false
var _visible_height := STANDING_HEIGHT
var _navigation_layers := 0

@onready var inventory: Inventory = $Inventory
@onready var abilities: Node = $Abilities
@onready var ground_state: GroundState = $StateMachine/Ground
@onready var traverse_state: TraverseState = $StateMachine/Traverse
@onready var swim_state: SwimState = $StateMachine/Swim
@onready var attack_state: AttackState = $StateMachine/Attack
@onready var work_state: WorkState = $StateMachine/Work
@onready var exchange: Exchange = $Exchange
@onready var dead_state: DeadState = $StateMachine/Dead
@onready var _collision: CollisionShape3D = $CollisionShape3D
@onready var _selection_ring: Node3D = $SelectionRing


func _ready() -> void:
	super()
	model.show_model(data.model)
	inventory.capacity = data.inventory_slots
	inventory.title = data.display_name
	inventory.items.assign(data.items)
	for scene: PackedScene in data.abilities:
		var ability: Ability = scene.instantiate()
		abilities.add_child(ability)
		_agent.navigation_layers |= ability.navigation_layers
	_navigation_layers = _agent.navigation_layers
	states.changed.connect(stance_changed.emit)
	health.went_down.connect(_on_went_down)
	inventory.changed.connect(_on_inventory_changed)
	if joins_on:
		remove_from_group(TEAM)
		MissionManager.facts_changed.connect(_on_facts_changed)


## Walks or runs to the closest reachable point. Running makes a crouching operative stand up.
func order_move(destination: Vector3, run := false) -> void:
	_target = null
	_move_to(destination, run)


## Goes to the object and uses it as soon as it is within reach.
func order_interact(target: Interactable, run := false) -> void:
	if is_down():
		return
	_target = target
	_target_point = target.focus_point(self)
	_looks_at_target = false
	_move_to(_target_point, run)


## Goes to the object and looks at it, without using it.
func order_look(target: Interactable, run := false) -> void:
	order_interact(target, run)
	_looks_at_target = true


## Looks from a place on the far side of an opening.
func peek(floor_point: Vector3, ahead: Vector3) -> void:
	ahead.y = 0.0
	peek_eye = Transform3D(Basis.looking_at(ahead), floor_point + Vector3.UP * PEEKING_HEIGHT)
	peeking = true


## Uses something from the backpack to feel better.
func use_remedy(item: ItemData) -> void:
	if health.current >= health.maximum:
		notice.emit("I'm not hurt.")
	elif inventory.remove(item):
		health.heal(item.heals)
		Sound.play(self, RUSTLE, 15.0)


## Puts something from the backpack into something else in there.
func mix(item: ItemData) -> void:
	if not inventory.has(item.goes_into):
		notice.emit("I need %s for that." % item.goes_into.display_name.to_lower())
	elif inventory.remove(item) and inventory.remove(item.goes_into):
		inventory.add(item.makes)
		Sound.play(self, RUSTLE, 15.0)
		notice.emit("Now I have %s." % item.makes.display_name.to_lower())


## Throws something from the backpack. It lies there until someone takes it.
func throw(item: ItemData, place: Vector3) -> void:
	var hand := head_position()
	var query := PhysicsRayQueryParameters3D.create(hand, place + Vector3.UP * 0.2, WORLD_LAYER)
	if states.current != ground_state or carrying:
		notice.emit("I can't throw anything now.")
	elif hand.distance_to(place) > THROWING_DISTANCE:
		notice.emit("That is too far away.")
	elif not get_world_3d().direct_space_state.intersect_ray(query).is_empty():
		notice.emit("There is something in the way.")
	elif inventory.remove(item):
		_move_to(global_position, false)
		work_state.start(&"throw", 0.6)
		face_at_once(place)
		Pickup.drop(get_parent(), item, place).fly_from(hand)


func toggle_crouch() -> void:
	if states.current == ground_state and not carrying:
		crouching = not crouching


func stance() -> String:
	return (states.current as OperativeState).stance()


func has_ability(id: StringName) -> bool:
	return get_ability(id) != null


func get_ability(id: StringName) -> Ability:
	for ability: Ability in abilities.get_children():
		if ability.id == id:
			return ability
	return null


## True when this operative's abilities allow a route on the given navigation layers.
func can_use_route(navigation_layers: int) -> bool:
	return _agent.navigation_layers & navigation_layers != 0


## Length of the walk to a point, or INF when it takes climbing or swimming.
func walking_distance(to: Vector3) -> float:
	var path := NavigationServer3D.map_get_path(
			get_world_3d().navigation_map, global_position, to, true, WALKING_LAYERS)
	if path.is_empty() or path[-1].distance_to(to) > 0.6:
		return INF
	var length := 0.0
	for i in range(1, path.size()):
		length += path[i - 1].distance_to(path[i])
	return length


## Crouching, kneeling and swimming operatives are harder to see.
func is_low() -> bool:
	return crouching or states.current == swim_state \
			or states.current == work_state and work_state.kneeling


func head_position() -> Vector3:
	return global_position + Vector3.UP * (_visible_height - 0.15)


func chest_position() -> Vector3:
	return global_position + Vector3.UP * _visible_height * 0.55


## Guards within the radius may hear it.
func make_noise(radius: float) -> void:
	Events.noise_made.emit(chest_position(), radius)


## Keeps the hands busy for a while before something happens. Guards who see it are not fooled by a
## uniform. Swimmers cannot kneel, so theirs happens at once.
func work_on(place: Vector3, work_seconds: float, finished: Callable) -> void:
	if states.current == ground_state:
		face_at_once(place)
		work_state.start(&"kneel", work_seconds, finished)
	else:
		finished.call()


## Crosses a ladder, window or climbable wall, and stays on the other side.
func traverse(link: TraversalLink, entry: Vector3, exit_point: Vector3) -> void:
	order_move(exit_point, running)
	traverse_state.start(link, entry, exit_point)


## True when there is nothing left to do.
func is_idle() -> bool:
	# Asking the agent while climbing would make it plan a route from the middle of the wall.
	return states.current not in [traverse_state, attack_state, work_state] \
			and _target == null and _agent.is_navigation_finished()


## Lifts a body. Carrying is slow, and leaves no hands free for climbing or swimming.
func pick_up(body: Enemy) -> void:
	crouching = false
	running = false
	carrying = body
	body.carrier = self
	Sound.play(self, RUSTLE, 15.0)
	_agent.navigation_layers = WALKING_LAYERS
	stance_changed.emit()


## Lays the body down where the operative stands, and returns it.
func put_down() -> Enemy:
	var body := carrying
	if body:
		carrying = null
		body.carrier = null
		Sound.play(self, RUSTLE, 15.0)
		body.global_position = global_position
		_agent.navigation_layers = _navigation_layers
		stance_changed.emit()
	return body


func save_state() -> Dictionary:
	var ability_states := {}
	for ability: Ability in abilities.get_children():
		ability_states[ability.id] = ability.save_state()
	return {
		"position": global_position,
		"rotation": rotation.y,
		"health": health.current,
		"condition": health.condition,
		"crouching": crouching,
		"items": inventory.save_state(),
		"abilities": ability_states,
		"carrying": carrying.save_id if carrying else &"",
	}


## Orders are not saved: the operative stands still and waits for new ones.
func load_state(state: Dictionary, nodes: Dictionary[StringName, Node]) -> void:
	global_position = state["position"]
	rotation.y = state["rotation"]
	reset_physics_interpolation()
	inventory.load_state(state["items"])
	crouching = state["crouching"]
	for ability: Ability in abilities.get_children():
		if state["abilities"].has(ability.id):
			ability.load_state(state["abilities"][ability.id], self)
	if state["carrying"]:
		pick_up(nodes[state["carrying"]] as Enemy)
	health.restore(state["health"], state["condition"])
	if is_down():
		model.play(&"down", 1.0, 0.0)


func show_selected(selected: bool) -> void:
	_selection_ring.visible = selected


# --- Used by the states ---

func ground_speed() -> float:
	if carrying:
		return data.walk_speed * CARRYING_SPEED_FACTOR
	if crouching:
		return data.crouch_speed
	return data.run_speed if running else data.walk_speed


## How far footsteps carry.
func footstep_noise() -> float:
	if crouching:
		return 0.0
	return data.run_noise if running else data.walk_noise


func standing_height() -> float:
	return CROUCHING_HEIGHT if crouching else STANDING_HEIGHT


## Sets the body height, and how far the body sinks below the operative's position.
func set_pose(height: float, sink: float) -> void:
	(_collision.shape as CapsuleShape3D).height = height
	_collision.position.y = height / 2.0 - sink
	model.position.y = -sink
	_visible_height = height - sink


func water_here() -> Water:
	for water: Water in get_tree().get_nodes_in_group("water"):
		if water.contains(global_position):
			return water
	return null


func update_interaction() -> void:
	# Someone else may have taken the item in the meantime.
	if not is_instance_valid(_target):
		_target = null
		return
	if _target is EnemyInteraction or _target is Exchange:
		_follow_target()
	if _can_reach(_target):
		var target := _target
		order_move(global_position, running)
		if _looks_at_target:
			target.look(self)
		else:
			target.interact(self)
	elif _agent.is_navigation_finished():
		_target = null
		notice.emit("I can't reach that.")


func update_search() -> void:
	if searching and (searching.get_parent() as Node3D).global_position.distance_to(global_position) > SEARCHING_DISTANCE:
		searching = null


func face_at_once(point: Vector3) -> void:
	rotation.y = atan2(point.x - global_position.x, point.z - global_position.z)


func _follow_target() -> void:
	_target_point = _target.focus_point(self)
	if _agent.target_position.distance_to(_target_point) > 0.5:
		_agent.target_position = _target_point


func _can_reach(target: Interactable) -> bool:
	var chest := global_position + Vector3.UP * CHEST_HEIGHT
	if chest.distance_to(_target_point) > target.reach:
		return false
	# Walls and floors block reaching, but the object itself does not.
	var query := PhysicsRayQueryParameters3D.create(
			chest, _target_point, WORLD_LAYER, [target.get_rid()])
	return get_world_3d().direct_space_state.intersect_ray(query).is_empty()


func _move_to(destination: Vector3, run: bool) -> void:
	if is_down():
		return
	searching = null
	peeking = false
	run = run and not carrying
	if states.current == work_state or states.current == attack_state and attack_state.can_be_interrupted():
		states.change_to(ground_state)
	if run:
		crouching = false
	running = run
	# An order into the water means swimming there, not walking to the nearest ladder first.
	for water: Water in get_tree().get_nodes_in_group("water"):
		water.set_wanted("%s goal" % data.id, can_use_route(SWIM_LAYER) and water.contains(destination))
	_agent.target_position = destination


func _on_link_reached(details: Dictionary) -> void:
	super(details)
	var link := (details["owner"] as Node).get_parent() as TraversalLink
	if link:
		traverse_state.start(link, details["link_entry_position"], details["link_exit_position"])


func _on_went_down() -> void:
	if data.death_fact:
		MissionManager.set_fact(data.death_fact)
	MissionManager.fail("The %s is dead." % data.display_name)
	put_down()
	for water: Water in get_tree().get_nodes_in_group("water"):
		water.set_wanted("%s goal" % data.id, false)
	_target = null
	searching = null
	peeking = false
	states.change_to(dead_state)


func _on_facts_changed() -> void:
	if not is_in_group(TEAM) and MissionManager.facts.has(joins_on):
		add_to_group(TEAM)
		Events.operative_joined.emit(self)


func _on_inventory_changed() -> void:
	for item: ItemData in inventory.items:
		if item.fact:
			MissionManager.set_fact(item.fact)
