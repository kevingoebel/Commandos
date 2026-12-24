extends Control
## The screen before a mission, and the first screen of the game.


func _ready() -> void:
	(%Title as Label).text = MissionManager.mission.title
	(%Picture as TextureRect).texture = MissionManager.mission.picture
	(%Text as Label).text = MissionManager.mission.briefing
	_list_missions()
	var start: Button = %Start
	start.pressed.connect(MissionManager.play)
	start.grab_focus()
	var load_button: Button = %Load
	load_button.pressed.connect(MissionManager.load_quicksave)
	load_button.disabled = SaveGame.read().is_empty()
	(%Quit as Button).pressed.connect(get_tree().quit)


## A button for every mission, so that each can be played without winning the ones before.
func _list_missions() -> void:
	var path := MissionManager.FIRST_MISSION
	while path:
		var mission: MissionData = load(path)
		var button := Button.new()
		button.text = mission.title
		button.disabled = mission == MissionManager.mission
		button.size_flags_horizontal = SIZE_EXPAND_FILL
		button.pressed.connect(MissionManager.show_briefing.bind(path))
		%Missions.add_child(button)
		path = mission.next_mission
