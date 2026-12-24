class_name InventoryPanel
extends PanelContainer
## Shows what the selected operative carries, next to what is being searched. While searching,
## clicking an item moves it to the other side. Otherwise it uses the item.

signal item_chosen(item: ItemData)

var _operative: Operative
var _container: Inventory
var _opened_by_player := false

@onready var _carried_title: Label = %CarriedTitle
@onready var _carried_items: VBoxContainer = %CarriedItems
@onready var _container_side: Control = %ContainerSide
@onready var _container_title: Label = %ContainerTitle
@onready var _container_items: VBoxContainer = %ContainerItems


func show_operative(operative: Operative) -> void:
	if _operative:
		_operative.inventory.changed.disconnect(_refresh)
		_operative.searching_changed.disconnect(_on_searching_changed)
	_operative = operative
	_operative.inventory.changed.connect(_refresh)
	_operative.searching_changed.connect(_on_searching_changed)
	_on_searching_changed()


func toggle() -> void:
	_opened_by_player = not visible
	if visible:
		_operative.searching = null
	_refresh()


func _on_searching_changed() -> void:
	if _container:
		_container.changed.disconnect(_refresh)
	_container = _operative.searching
	if _container:
		_container.changed.connect(_refresh)
	_refresh()


func _refresh() -> void:
	visible = _opened_by_player or _container != null
	_container_side.visible = _container != null
	var carried := _operative.inventory
	_carried_title.text = "%s  %d / %d" % [_operative.data.display_name, carried.items.size(), carried.capacity]
	_fill(_carried_items, carried, _container)
	if _container:
		_container_title.text = _container.title.capitalize()
		_fill(_container_items, _container, carried)


func _fill(list: VBoxContainer, from: Inventory, to: Inventory) -> void:
	for child: Node in list.get_children():
		list.remove_child(child)
		child.queue_free()
	for item: ItemData in from.items:
		var button := Button.new()
		button.text = item.display_name
		button.tooltip_text = item.description
		button.icon = item.icon
		button.add_theme_constant_override("icon_max_width", 30)
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.disabled = to.is_full() if to else not item.can_be_used()
		# Keyboard focus would steal the arrow keys from the camera.
		button.focus_mode = Control.FOCUS_NONE
		if to:
			button.pressed.connect(func() -> void: from.move_to(to, item))
		else:
			button.pressed.connect(item_chosen.emit.bind(item))
		list.add_child(button)
	if from.items.is_empty():
		var empty := Label.new()
		empty.text = "Empty"
		list.add_child(empty)
