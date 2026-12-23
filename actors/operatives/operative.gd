class_name Operative
extends CharacterBody3D
## A playable character. Carries out orders and never reads input itself.
## How it moves is decided by its current state.

signal stance_changed
signal searching_changed
## A short message for the player, such as "The door is locked."
signal notice(text: String)

const STANDING_HEIGHT := 1.8
const CROUCHING_HEIGHT := 1.1
const CHEST_HEIGHT := 1.0
const TURN_SPEED := 12.0
const WORLD_LAYER := 1
## Navigation layers that need no climbing or swimming: walk and door.
const WALKING_LAYERS := 0b11

@export var data: CharacterData

var crouching := false:
	set(value):
		if crouching == value:
			return
		crouching = value
		set_pose(standing_height(), 0.0)
		stance_changed.emit()

var running := false

## The container being searched. Moving away ends the search.
var searching: ItemContainer:
	set(value):
		if searching == value:
			return
		searching = value
		searching_changed.emit()

var _target: Interactable
var _target_point := Vector3.ZERO

@onready var inventory: Inventory = $Inventory
@onready var abilities: Node = $Abilities
@onready var states: StateMachine = $StateMachine
@onready var ground_state: GroundState = $StateMachine/Ground
@onready var traverse_state: TraverseState = $StateMachine/Traverse
@onready var swim_state: SwimState = $StateMachine/Swim
@onready var _agent: NavigationAgent3D = $NavigationAgent3D
@onready var _collision: CollisionShape3D = $CollisionShape3D
@onready var _model: Node3D = $Model
@onready var _selection_ring: Node3D = $SelectionRing


func _ready() -> void:
	inventory.capacity = data.inventory_slots
	for scene: PackedScene in data.abilities:
		var ability: Ability = scene.instantiate()
		abilities.add_child(ability)
		_agent.navigation_layers |= ability.navigation_layers
	_agent.link_reached.connect(_on_link_reached)
	states.changed.connect(stance_changed.emit)


## Walks or runs to the closest reachable point. Running makes a crouching operative stand up.
func order_move(destination: Vector3, run := false) -> void:
	_target = null
	_move_to(destination, run)


## Goes to the object and uses it as soon as it is within reach.
func order_interact(target: Interactable, run := false) -> void:
	_target = target
	_target_point = target.focus_point(self)
	_move_to(_target_point, run)


func toggle_crouch() -> void:
	if states.current == ground_state:
		crouching = not crouching


func stance() -> String:
	return (states.current as OperativeState).stance()


func has_ability(id: StringName) -> bool:
	return abilities.get_children().any(func(ability: Ability) -> bool: return ability.id == id)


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


## Crosses a ladder, window or climbable wall, and stays on the other side.
func traverse(link: TraversalLink, entry: Vector3, exit_point: Vector3) -> void:
	order_move(exit_point, running)
	traverse_state.start(link, entry, exit_point)


## True when there is nothing left to do.
func is_idle() -> bool:
	# Asking the agent while climbing would make it plan a route from the middle of the wall.
	return states.current != traverse_state and _target == null and _agent.is_navigation_finished()


func show_selected(selected: bool) -> void:
	_selection_ring.visible = selected


# --- Used by the states ---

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


func ground_speed() -> float:
	if crouching:
		return data.crouch_speed
	return data.run_speed if running else data.walk_speed


func standing_height() -> float:
	return CROUCHING_HEIGHT if crouching else STANDING_HEIGHT


## Sets the body height, and how far the body sinks below the operative's position.
func set_pose(height: float, sink: float) -> void:
	(_collision.shape as CapsuleShape3D).height = height
	_collision.position.y = height / 2.0 - sink
	_model.scale.y = height / STANDING_HEIGHT
	_model.position.y = -sink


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
	if _can_reach(_target):
		var target := _target
		order_move(global_position, running)
		target.interact(self)
	elif _agent.is_navigation_finished():
		_target = null
		notice.emit("I can't reach that.")


func _can_reach(target: Interactable) -> bool:
	var chest := global_position + Vector3.UP * CHEST_HEIGHT
	if chest.distance_to(_target_point) > target.reach:
		return false
	# Walls and floors block reaching, but the object itself does not.
	var query := PhysicsRayQueryParameters3D.create(
			chest, _target_point, WORLD_LAYER, [target.get_rid()])
	return get_world_3d().direct_space_state.intersect_ray(query).is_empty()


func _move_to(destination: Vector3, run: bool) -> void:
	searching = null
	if run:
		crouching = false
	running = run
	_agent.target_position = destination


func _on_link_reached(details: Dictionary) -> void:
	var link := (details["owner"] as Node).get_parent()
	if link is Door:
		(link as Door).set_open(true)
	elif link is TraversalLink:
		traverse_state.start(link as TraversalLink,
				details["link_entry_position"], details["link_exit_position"])
