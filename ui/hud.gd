extends Control
## Shows the selected operative and the controls.

@export var player_controller: PlayerController

var _operative: Operative

@onready var _name_label: Label = %NameLabel
@onready var _stance_label: Label = %StanceLabel


func _ready() -> void:
	player_controller.selection_changed.connect(_on_selection_changed)
	if player_controller.selected:
		_on_selection_changed(player_controller.selected)


func _on_selection_changed(operative: Operative) -> void:
	if _operative:
		_operative.crouching_changed.disconnect(_on_crouching_changed)
	_operative = operative
	_operative.crouching_changed.connect(_on_crouching_changed)
	_name_label.text = operative.data.display_name
	_on_crouching_changed(operative.crouching)


func _on_crouching_changed(crouching: bool) -> void:
	_stance_label.text = "Crouching" if crouching else "Standing"
