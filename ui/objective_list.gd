class_name ObjectiveList
extends Label
## The objectives of the current mission, and how they stand.


func _ready() -> void:
	MissionManager.facts_changed.connect(_refresh)
	_refresh()


func _refresh() -> void:
	var lines := PackedStringArray()
	for objective: ObjectiveData in MissionManager.mission.objectives:
		var line := "[ ]"
		if MissionManager.is_failed(objective):
			line = "[failed]"
		# Something to avoid is only certain once the mission is over.
		elif MissionManager.is_met(objective) \
				and (not objective.avoid or MissionManager.status == MissionManager.Status.WON):
			line = "[x]"
		line += " " + objective.description
		lines.append(line + " (optional)" if objective.optional else line)
	text = "\n".join(lines)
