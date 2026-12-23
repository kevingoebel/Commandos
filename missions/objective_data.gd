class_name ObjectiveData
extends Resource
## One thing to achieve. It names an outcome (a fact), never a method, so anything in the level
## that brings the outcome about is a valid solution.

@export var description := ""
## Set by sabotage points, items, the extraction zone or the alarm.
@export var fact: StringName
@export var optional := false
## The fact must not happen. Unless the objective is optional, the mission fails when it does.
@export var avoid := false
