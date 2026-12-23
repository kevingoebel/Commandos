extends Control
## Shows the selected operative, prompts, short messages, the inventory and the controls.

const NOTICE_SECONDS := 3.0
const PROMPT_OFFSET := Vector2(20, 20)

@export var player_controller: PlayerController

var _operative: Operative

@onready var _name_label: Label = %NameLabel
@onready var _stance_label: Label = %StanceLabel
@onready var _abilities_label: Label = %AbilitiesLabel
@onready var _health_bar: ProgressBar = %HealthBar
@onready var _alarm: Control = %Alarm
@onready var _failed: Control = %Failed
@onready var _prompt: Control = %Prompt
@onready var _prompt_label: Label = %PromptLabel
@onready var _notice: Control = %Notice
@onready var _notice_label: Label = %NoticeLabel
@onready var _notice_timer: Timer = %NoticeTimer
@onready var _inventory_panel: InventoryPanel = %InventoryPanel


func _ready() -> void:
	player_controller.selection_changed.connect(_on_selection_changed)
	player_controller.all_operatives_down.connect(_failed.show)
	Events.alarm_changed.connect(_alarm.set_visible)
	_notice_timer.timeout.connect(_notice.hide)
	if player_controller.selected:
		_on_selection_changed(player_controller.selected)


func _process(_delta: float) -> void:
	var target := player_controller.hovered
	_prompt.visible = target != null
	if target:
		_prompt_label.text = target.prompt()
		_prompt.position = get_local_mouse_position() + PROMPT_OFFSET


func _unhandled_input(event: InputEvent) -> void:
	if _operative and event.is_action_pressed("toggle_inventory"):
		_inventory_panel.toggle()


func _on_selection_changed(operative: Operative) -> void:
	if _operative:
		_operative.stance_changed.disconnect(_on_stance_changed)
		_operative.notice.disconnect(_on_notice)
		_operative.health.changed.disconnect(_on_health_changed)
	_operative = operative
	_operative.stance_changed.connect(_on_stance_changed)
	_operative.notice.connect(_on_notice)
	_operative.health.changed.connect(_on_health_changed)
	_name_label.text = operative.data.display_name
	_on_stance_changed()
	_on_health_changed()
	_show_abilities()
	_inventory_panel.show_operative(operative)


func _on_stance_changed() -> void:
	_stance_label.text = _operative.stance()


func _on_health_changed() -> void:
	_health_bar.max_value = _operative.health.maximum
	_health_bar.value = _operative.health.current


func _show_abilities() -> void:
	var names := PackedStringArray()
	for ability: Ability in _operative.abilities.get_children():
		names.append(ability.display_name + _key_hint(ability.input_action))
	_abilities_label.text = ", ".join(names)
	_abilities_label.visible = not names.is_empty()


## The key for an action, such as " (T)".
func _key_hint(action: StringName) -> String:
	if not action:
		return ""
	var key := InputMap.action_get_events(action)[0] as InputEventKey
	return " (%s)" % OS.get_keycode_string(key.physical_keycode)


func _on_notice(text: String) -> void:
	_notice_label.text = text
	_notice.show()
	_notice_timer.start(NOTICE_SECONDS)
