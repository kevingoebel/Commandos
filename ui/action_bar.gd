class_name ActionBar
extends PanelContainer
## Buttons for everything the selected operative can do.

const BUTTON: PackedScene = preload("res://ui/action_button.tscn")

var _operative: Operative

@onready var _crouch: ActionButton = %Crouch
@onready var _stand: ActionButton = %Stand
@onready var _abilities: HBoxContainer = %Abilities


func show_operative(operative: Operative) -> void:
	if _operative:
		_operative.stance_changed.disconnect(_refresh)
	_operative = operative
	_operative.stance_changed.connect(_refresh)
	for button: Node in _abilities.get_children():
		_abilities.remove_child(button)
		button.queue_free()
	for ability: Ability in operative.abilities.get_children():
		var button: ActionButton = BUTTON.instantiate()
		button.action = ability.input_action
		button.icon = ability.icon
		button.tooltip_text = ability.hint
		if not ability.input_action:
			button.pressed.connect(ability.activate.bind(operative))
		_abilities.add_child(button)
	(%Separator as Control).visible = _abilities.get_child_count() > 0
	_refresh()


func _refresh() -> void:
	# Both belong to the same key, so only the other stance can be chosen.
	_crouch.disabled = _operative.crouching
	_stand.disabled = not _operative.crouching
	for i in _abilities.get_child_count():
		(_abilities.get_child(i) as Button).text = (_operative.abilities.get_child(i) as Ability).display_name
