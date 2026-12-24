class_name SaveGame
extends RefCounted
## Writes the state of a running mission to a file, and puts it back into a fresh level.
##
## Every node with a save_id looks after its own state, in save_state() and load_state().

## Raise this when old files can no longer be read.
const VERSION := 3

## Tests use a file of their own, so they never touch the player's.
static var path := "user://quicksave.save"


## Why the game cannot be saved right now, or nothing when it can.
static func obstacle(tree: SceneTree) -> String:
	if MissionManager.status != MissionManager.Status.RUNNING:
		return "The mission is over."
	for operative: Operative in tree.get_nodes_in_group("operatives"):
		if operative.states.current in [operative.traverse_state, operative.attack_state]:
			return "You can't save during a climb or an attack."
	return ""


static func capture(level: Node, selected: Operative) -> Dictionary:
	var objects := {}
	var nodes := _saveable_nodes(level)
	for id: StringName in nodes:
		objects[id] = nodes[id].call("save_state")
	return {
		"version": VERSION,
		"mission": MissionManager.mission.resource_path,
		"facts": MissionManager.facts,
		"seconds": MissionManager.seconds,
		"selected": selected.save_id,
		"objects": objects,
		"dropped": level.get_tree().get_nodes_in_group(Pickup.DROPPED).map(
				func(pickup: Pickup) -> Array: return [pickup.item.resource_path, pickup.global_position]),
	}


## Returns the operative who was selected.
static func restore(level: Node, state: Dictionary) -> Operative:
	Sound.muted = true
	MissionManager.facts.assign(state["facts"])
	MissionManager.facts_changed.emit()
	# Files from before the mission clock do not have it.
	MissionManager.seconds = state.get("seconds", 0.0)
	var objects: Dictionary = state["objects"]
	var nodes := _saveable_nodes(level)
	# Hiding places and operatives refer to guards, so guards come first.
	var guards := nodes.keys().filter(func(id: StringName) -> bool: return nodes[id] is Enemy)
	var others := nodes.keys().filter(func(id: StringName) -> bool: return nodes[id] is not Enemy)
	for id: StringName in guards + others:
		if objects.has(id):
			nodes[id].call("load_state", objects[id], nodes)
		elif nodes[id] is Pickup:
			# Someone had already taken it.
			nodes[id].queue_free()
	for dropped: Array in state["dropped"]:
		Pickup.drop(level, load(dropped[0]) as ItemData, dropped[1])
	Sound.muted = false
	return nodes.get(state["selected"])


## Replaces the previous file only once the new one is complete.
static func write(state: Dictionary) -> bool:
	var unfinished := path + ".tmp"
	var file := FileAccess.open(unfinished, FileAccess.WRITE)
	if file == null or not file.store_var(state):
		return false
	file.close()
	return DirAccess.rename_absolute(unfinished, path) == OK


## Returns an empty dictionary when there is no usable file.
static func read() -> Dictionary:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null or file.get_length() < 8:
		return {}
	var state: Variant = file.get_var()
	if state is Dictionary and (state as Dictionary).get("version") == VERSION \
			and ResourceLoader.exists(str((state as Dictionary).get("mission"))):
		return state
	return {}


static func _saveable_nodes(level: Node) -> Dictionary[StringName, Node]:
	var result: Dictionary[StringName, Node] = {}
	for node: Node in level.find_children("*", "", true, false):
		var id: Variant = node.get("save_id")
		if id:
			result[id] = node
	return result
