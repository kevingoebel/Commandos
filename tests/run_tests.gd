extends SceneTree
## Runs every test_* method in every tests/test_*.gd file.
## A test fails if it logs any engine or script error, so plain assert() is enough.
##
## godot --headless --fixed-fps 60 --path . --script res://tests/run_tests.gd
##
## Add "-- combat house" to run only the files with these words in their names.

const TEST_DIR := "res://tests/"
const TIMEOUT_SECONDS := 60.0
## The level used by tests that load the main scene.
const TEST_MISSION := "res://levels/test/stealth_mission.tres"


class ErrorCounter extends Logger:
	var count := 0

	func _log_error(_function: String, _file: String, _line: int, _code: String,
			_rationale: String, _editor_notify: bool, error_type: int,
			_script_backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			count += 1


func _initialize() -> void:
	_run()


## A test awaiting a signal that never fires would otherwise hang forever.
## Uses real time, because --fixed-fps makes game time run faster.
func _process(_delta: float) -> bool:
	if Time.get_ticks_msec() > TIMEOUT_SECONDS * 1000.0:
		print("FAIL  timed out after %d seconds" % TIMEOUT_SECONDS)
		quit(1)
	return false


func _run() -> void:
	var errors := ErrorCounter.new()
	OS.add_logger(errors)
	# Autoloads and the root window are only ready after the first frame.
	await process_frame
	var mission_manager := root.get_node("MissionManager")
	(load("res://core/save_game.gd") as GDScript).set("path", "user://test.save")
	var words := OS.get_cmdline_user_args()

	var passed := 0
	var failed := 0
	for file: String in ResourceLoader.list_directory(TEST_DIR):
		if not (file.begins_with("test_") and file.ends_with(".gd")):
			continue
		if words and not Array(words).any(func(word: String) -> bool: return file.contains(word)):
			continue
		var errors_before_load := errors.count
		var script: GDScript = load(TEST_DIR + file)
		if errors.count > errors_before_load or script == null or not script.can_instantiate():
			print("FAIL  %s (does not load)" % file)
			failed += 1
			continue
		for method: Dictionary in script.get_script_method_list():
			var method_name: String = method["name"]
			if not method_name.begins_with("test_"):
				continue
			var test: Node = script.new()
			mission_manager.set("mission", load(TEST_MISSION))
			mission_manager.call("begin")
			root.add_child(test)
			var errors_before := errors.count
			await test.call(method_name)
			test.free()
			# A mission that ends opens a menu, which pauses the game.
			paused = false
			var ok := errors.count == errors_before
			print("%s  %s: %s" % ["PASS" if ok else "FAIL", file, method_name])
			if ok:
				passed += 1
			else:
				failed += 1

	print("%d passed, %d failed" % [passed, failed])
	OS.remove_logger(errors)
	# Lets the audio thread release the last sounds, which would be reported as leaks.
	await process_frame
	OS.delay_msec(200)
	await process_frame
	quit(0 if failed == 0 and passed > 0 else 1)
