@tool
class_name WireFence
extends TraversalLink
## Four metres of wire fence that someone with wire cutters can open. Operatives crawl through the
## hole, and guards do not. Everyone can see through the fence.
##
## Bake the navigation mesh again after placing one, unless it replaces another fence.

const CUTTING_SECONDS := 4.0
const WIRE_CUTTERS: ItemData = preload("res://inventory/items/wire_cutters.tres")
const SNIP: AudioStream = preload("res://assets/audio/cut_cable.ogg")

var cut := false


func _ready() -> void:
	super()
	_show()


func prompt(operative: Operative) -> String:
	return prompt_text if cut else "Cut the wire" if operative.inventory.has(WIRE_CUTTERS) else "Wire fence"


func interact(operative: Operative) -> void:
	if cut:
		super(operative)
	elif operative.inventory.has(WIRE_CUTTERS):
		operative.work_on(global_position, CUTTING_SECONDS, _cut_open)
	else:
		operative.notice.emit("I need wire cutters for that.")


func look_prompt(_operative: Operative) -> String:
	return ""


func save_state() -> Dictionary:
	return {"cut": cut}


func load_state(state: Dictionary, _nodes: Dictionary[StringName, Node]) -> void:
	cut = state["cut"]
	_show()


func _cut_open() -> void:
	cut = true
	Sound.play(self, SNIP, 15.0)
	_show()


func _show() -> void:
	($Whole as Node3D).visible = not cut
	($Cut as Node3D).visible = cut
	_link().enabled = cut
