extends Control
## The screen before a mission, and the first screen of the game.


func _ready() -> void:
	(%Title as Label).text = MissionManager.mission.title
	(%Text as Label).text = MissionManager.mission.briefing
	var start: Button = %Start
	start.pressed.connect(MissionManager.play)
	start.grab_focus()
	var load_button: Button = %Load
	load_button.pressed.connect(MissionManager.load_quicksave)
	load_button.disabled = SaveGame.read().is_empty()
	(%Quit as Button).pressed.connect(get_tree().quit)
