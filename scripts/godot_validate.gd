extends SceneTree
func _initialize():
 var failed = false
 var dir = DirAccess.open("res://generated")
 if dir == null:
  quit(1)
  return
 var count = 0
 for file in dir.get_files():
  if not file.ends_with(".glb"):
   continue
  count += 1
  var document = GLTFDocument.new()
  var state = GLTFState.new()
  var err = document.append_from_file("res://generated/" + file, state)
  if err != OK:
   push_error("GLTF parse failed: " + file)
   failed = true
   continue
  var node = document.generate_scene(state)
  if node == null:
   push_error("Scene generation failed: " + file)
   failed = true
   continue
  node.free()
 print("Checked GLB files: ", count)
 quit(1 if failed or count == 0 else 0)
