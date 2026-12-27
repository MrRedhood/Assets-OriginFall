extends SceneTree

func check_model(path: String) -> bool:
    var document := GLTFDocument.new()
    var state := GLTFState.new()
    if document.append_from_file(path, state) != OK:
        return false
    var root_node := document.generate_scene(state)
    if root_node == null:
        return false
    var stack := [root_node]
    var valid := true
    var surfaces := 0
    while not stack.is_empty():
        var child: Node = stack.pop_back()
        stack.append_array(child.get_children())
        if child is Camera3D or child is Light3D:
            valid = false
        if child is MeshInstance3D:
            var mesh: Mesh = child.mesh
            if mesh == null or not mesh.get_aabb().size.is_finite():
                valid = false
                break
            for index in mesh.get_surface_count():
                surfaces += 1
                if mesh.surface_get_material(index) == null:
                    valid = false
    root_node.free()
    return valid and surfaces > 0

func _initialize() -> void:
    var dir := DirAccess.open("res://generated")
    if dir == null:
        quit(1)
        return
    var count := 0
    for file in dir.get_files():
        if file.ends_with(".glb"):
            if not check_model("res://generated/" + file):
                push_error("Failed to load " + file)
                quit(1)
                return
            count += 1
    print("Checked GLB files: ", count)
    quit(0 if count > 0 else 1)
