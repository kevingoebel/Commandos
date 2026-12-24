extends Control
## Everything on the screen during a mission: the team, the actions, the map, the objectives,
## prompts, short messages and the inventory.

const NOTICE_SECONDS := 3.0
const PROMPT_OFFSET := Vector2(20, 20)
const CARD: PackedScene = preload("res://ui/operative_card.tscn")

@export var player_controller: PlayerController

var _operative: Operative

@onready var _name_label: Label = %NameLabel
@onready var _stance_label: Label = %StanceLabel
@onready var _cards: HBoxContainer = %Cards
@onready var _action_bar: ActionBar = %ActionBar
@onready var _alarm: Control = %Alarm
@onready var _prompt: Control = %Prompt
@onready var _prompt_label: Label = %PromptLabel
@onready var _look_label: Label = %LookLabel
@onready var _notice: Control = %Notice
@onready var _notice_label: Label = %NoticeLabel
@onready var _notice_timer: Timer = %NoticeTimer
@onready var _inventory_panel: InventoryPanel = %InventoryPanel


func _ready() -> void:
	(%Minimap as Minimap).player_controller = player_controller
	(%Highlights as Highlights).player_controller = player_controller
	_inventory_panel.item_chosen.connect(player_controller.use_item)
	for operative: Operative in get_tree().get_nodes_in_group("operatives"):
		_add_card(operative)
	Events.operative_joined.connect(_add_card)
	player_controller.selection_changed.connect(_on_selection_changed)
	Events.notice.connect(_on_notice)
	Events.alarm_changed.connect(_alarm.set_visible)
	_notice_timer.timeout.connect(_notice.hide)
	if player_controller.selected:
		_on_selection_changed(player_controller.selected)


func _process(_delta: float) -> void:
	var target := player_controller.hovered
	var choosing := player_controller.target_text
	_prompt.visible = target != null or not choosing.is_empty()
	if not _prompt.visible:
		return
	_prompt_label.text = choosing if choosing else target.prompt(_operative)
	var look := target.look_prompt(_operative) if target else ""
	_look_label.visible = not look.is_empty() and choosing.is_empty()
	_look_label.text = "Right-click: %s" % look.to_lower()
	_prompt.reset_size()
	_prompt.position = get_local_mouse_position() + PROMPT_OFFSET


func _unhandled_input(event: InputEvent) -> void:
	if _operative and event.is_action_pressed("toggle_inventory"):
		_inventory_panel.toggle()


func _add_card(operative: Operative) -> void:
	var card: OperativeCard = CARD.instantiate()
	_cards.add_child(card)
	card.show_operative(operative, _cards.get_child_count())
	card.pressed.connect(player_controller.select.bind(operative))


func _on_selection_changed(operative: Operative) -> void:
	if _operative:
		_operative.stance_changed.disconnect(_on_stance_changed)
		_operative.notice.disconnect(_on_notice)
	_operative = operative
	_operative.stance_changed.connect(_on_stance_changed)
	_operative.notice.connect(_on_notice)
	_name_label.text = operative.data.display_name
	_on_stance_changed()
	for card: OperativeCard in _cards.get_children():
		card.show_selected(card.operative == operative)
	_action_bar.show_operative(operative)
	_inventory_panel.show_operative(operative)
	(%PeekView as PeekView).operative = operative


func _on_stance_changed() -> void:
	_stance_label.text = _operative.stance()


func _on_notice(text: String) -> void:
	_notice_label.text = text
	_notice.show()
	_notice_timer.start(NOTICE_SECONDS)
