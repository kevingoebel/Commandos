extends Node3D
## Loads the level of the current mission, and saves and loads the game.

## Regions of a new level join the navigation map a few frames after they appear.
const NAVIGATION_FRAMES := 5
## On larger screens the 3D view is drawn with this many lines and enlarged, which saves a lot
## of power. Text and buttons stay sharp. With the smooth edges from the project settings, more
## lines cannot be seen.
const MAX_LINES := 1200.0

var _level: Node

@onready var _player_controller: PlayerController = $PlayerController


# Before the children are ready, because they look for the operatives in the level.
func _enter_tree() -> void:
	MissionManager.begin()
	_level = (load(MissionManager.mission.level) as PackedScene).instantiate()
	_level.name = "Level"
	$World.add_child(_level)
	($TacticalCamera as TacticalCamera).bounds = MissionManager.mission.camera_bounds


func _ready() -> void:
	get_window().size_changed.connect(_limit_resolution)
	_limit_resolution()
	_player_controller.all_operatives_down.connect(
			MissionManager.fail.bind("All operatives are down."))
	if MissionManager.saved_game:
		var state := MissionManager.saved_game
		MissionManager.saved_game = {}
		# Guards who are restored in the middle of a search need a route at once.
		for i in NAVIGATION_FRAMES:
			await get_tree().physics_frame
		var selected := SaveGame.restore(_level, state)
		_player_controller.select(selected)
		_player_controller.camera.focus_on(selected.global_position)


func _process(delta: float) -> void:
	if MissionManager.status == MissionManager.Status.RUNNING:
		MissionManager.seconds += delta


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("quick_save"):
		quicksave()
	elif event.is_action_pressed("quick_load"):
		MissionManager.load_quicksave()


func _limit_resolution() -> void:
	get_window().scaling_3d_scale = minf(1.0, MAX_LINES / get_window().size.y)


func quicksave() -> void:
	var obstacle := SaveGame.obstacle(get_tree())
	if obstacle:
		Events.notice.emit(obstacle)
	elif SaveGame.write(SaveGame.capture(_level, _player_controller.selected)):
		Events.notice.emit("Game saved.")
	else:
		Events.notice.emit("The game could not be saved.")
