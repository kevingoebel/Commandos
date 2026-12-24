class_name Inventory
extends Node
## A list of items carried by an operative or stored in a container.

signal changed

@export var items: Array[ItemData] = []
## Highest number of items. Zero means unlimited.
@export var capacity := 0

## Whose or what it is, for the player.
var title := ""


func has(item: ItemData) -> bool:
	return items.has(item)


func is_full() -> bool:
	return capacity > 0 and items.size() >= capacity


## Returns false when there is no room.
func add(item: ItemData) -> bool:
	if is_full():
		return false
	items.append(item)
	changed.emit()
	return true


## Returns false, and moves nothing, when the item is not here or the other inventory is full.
func move_to(other: Inventory, item: ItemData) -> bool:
	if not has(item) or not other.add(item):
		return false
	items.erase(item)
	changed.emit()
	return true


## Returns false when the item is not here.
func remove(item: ItemData) -> bool:
	if not has(item):
		return false
	items.erase(item)
	changed.emit()
	return true


func save_state() -> Array:
	return items.map(func(item: ItemData) -> String: return item.resource_path)


func load_state(paths: Array) -> void:
	items.assign(paths.map(func(path: String) -> ItemData: return load(path)))
	changed.emit()
