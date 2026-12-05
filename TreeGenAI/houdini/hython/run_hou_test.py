from run_hou import get_hou

hou = get_hou()
print("연동 준비 완료:", hou.applicationVersionString())

obj = hou.node("/obj")
geo_node = obj.createNode("geo", "VSCode_geo")
my_box = geo_node.createNode("box", "myBox")

output = geo_node.createNode("output", "OUT_BOX")
output.setInput(0, my_box)
output.setDisplayFlag(True)
output.setRenderFlag(True)
output.moveToGoodPosition(move_inputs=False, move_outputs=False)

print(f"생성된 박스 경로: {my_box.path()}")
print("모든 작업 완료!")
