extends Control
## The menu during a mission: paused, won or lost. The game stands still while it is open.

signal save_requested

## Time to see what happened before the menu appears.
const RESULT_DELAY := 1.5

@onready var _title: Label = %Title
@onready var _reason: Label = %Reason
@onready var _resume: Button = %Resume
@onready var _next: Button = %Next
@onready var _restart: Button = %Restart
@onready var _save: Button = %Save
@onready var _load: Button = %Load


func _ready() -> void:
	hide()
	MissionManager.ended.connect(_on_mission_ended)
	_resume.pressed.connect(_close)
	_next.pressed.connect(func() -> void:
		MissionManager.show_briefing(MissionManager.mission.next_mission))
	_restart.pressed.connect(MissionManager.play)
	_save.pressed.connect(func() -> void:
		_close()
		save_requested.emit())
	_load.pressed.connect(MissionManager.load_quicksave)
	(%Quit as Button).pressed.connect(get_tree().quit)


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("pause") or MissionManager.status != MissionManager.Status.RUNNING:
		return
	if visible:
		_close()
	else:
		_open("Paused", _resume)


func _on_mission_ended() -> void:
	create_tween().tween_callback(_show_result).set_delay(RESULT_DELAY)


func _show_result() -> void:
	if MissionManager.status == MissionManager.Status.LOST:
		_open("Mission failed", _restart)
	else:
		_open("Mission accomplished", _next if MissionManager.mission.next_mission else _restart)


func _open(title: String, first_button: Button) -> void:
	var running := MissionManager.status == MissionManager.Status.RUNNING
	_title.text = title
	_reason.text = MissionManager.reason
	_reason.visible = not _reason.text.is_empty()
	_resume.visible = running
	_save.visible = running
	_next.visible = MissionManager.status == MissionManager.Status.WON \
			and not MissionManager.mission.next_mission.is_empty()
	_load.disabled = SaveGame.read().is_empty()
	show()
	first_button.grab_focus()
	get_tree().paused = true


func _close() -> void:
	hide()
	get_tree().paused = false
