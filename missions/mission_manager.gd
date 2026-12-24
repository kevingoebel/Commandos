extends Node
## The current mission: which facts are true, and whether it is won or lost. Also moves between
## the briefing and the level. Available everywhere as MissionManager.

signal facts_changed
signal ended

enum Status { RUNNING, WON, LOST }

const FIRST_MISSION := "res://missions/mission_01.tres"
const BRIEFING_SCENE := "res://ui/briefing.tscn"
const LEVEL_SCENE := "res://core/main.tscn"
const ALARM_FACT := &"alarm_raised"

var mission: MissionData = load(FIRST_MISSION)
var status := Status.RUNNING
var facts: Array[StringName] = []
## How long the mission has been running.
var seconds := 0.0
## Why the mission was lost.
var reason := ""
## A loaded game, waiting for its level.
var saved_game := {}


func _ready() -> void:
	Events.alarm_changed.connect(func(active: bool) -> void:
		if active:
			set_fact(ALARM_FACT))


## Forgets everything that happened. The level calls this when it starts.
func begin() -> void:
	status = Status.RUNNING
	facts = []
	seconds = 0.0
	reason = ""
	facts_changed.emit()


## Records that something is true, or no longer true, and checks the objectives.
func set_fact(fact: StringName, value := true) -> void:
	if status != Status.RUNNING or facts.has(fact) == value:
		return
	if value:
		facts.append(fact)
	else:
		facts.erase(fact)
	facts_changed.emit()

	var required := mission.objectives.filter(
			func(objective: ObjectiveData) -> bool: return not objective.optional)
	for objective: ObjectiveData in required:
		if is_failed(objective):
			fail("Objective failed: %s" % objective.description)
			return
	if not required.is_empty() and required.all(is_met):
		_end(Status.WON)


func is_met(objective: ObjectiveData) -> bool:
	return facts.has(objective.fact) != objective.avoid


func is_failed(objective: ObjectiveData) -> bool:
	return objective.avoid and facts.has(objective.fact)


func fail(why: String) -> void:
	if status == Status.RUNNING:
		reason = why
		_end(Status.LOST)


func show_briefing(path: String) -> void:
	mission = load(path)
	begin()
	_change_scene(BRIEFING_SCENE)


## Starts the current mission from the beginning.
func play() -> void:
	saved_game = {}
	_change_scene(LEVEL_SCENE)


func load_quicksave() -> void:
	var state := SaveGame.read()
	if state.is_empty():
		Events.notice.emit("There is no saved game to load.")
		return
	mission = load(state["mission"])
	saved_game = state
	_change_scene(LEVEL_SCENE)


func _end(result: Status) -> void:
	status = result
	facts_changed.emit()
	ended.emit()


func _change_scene(path: String) -> void:
	get_tree().paused = false
	get_tree().change_scene_to_file(path)
