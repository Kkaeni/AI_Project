from run_hou import get_hou
import random

hou = get_hou()
obj = hou.node("/obj")
obj.layoutChildren()

# 생성한 나무들의 설정을 모아 둘 리스트
tree_params = []

for i in range(6):
    params = {
            "trunk_length" : random.uniform(5.0, 10.0),
            "trunk_radius" : random.uniform(0.2, 0.5),
            "trunk_ln" : True,
            }
    

    tree_params.append(params)

    # 나무마다 별도의 Geometry 생성
    geo = obj.createNode("geo", f"TestGeo_{i + 1:02d}")

    geo.parm("tx").set(i * 15.0)



    #Generator Trunk  exact_type_name은 입력한 타입 이름과 정확하게 일치하는 노드를 생성
    trunk_gen = geo.createNode("labs::tree_trunk_generator::1.1", "tree_trunk_generator", exact_type_name = True)

    # 딕셔너리에 저장한 값을 셀제 파라미터에 적용
    trunk_gen.parm("trunk_length").set(params["trunk_length"])
    trunk_gen.parm("rad").set(params["trunk_radius"])
    trunk_gen.parm("enable_line_noise").set(params["trunk_ln"])

    # Generate Branch
    branch_gen_01 = geo.createNode("labs::tree_branch_generator::1.2", "tree_branch_generator_01", exact_type_name = True)
    branch_gen_02 = geo.createNode("labs::tree_branch_generator::1.2", "tree_branch_generator_02", exact_type_name = True)

    # Generator Leaf
    leaf_gen = geo.createNode("labs::tree_leaf_generator::1.0", "tree_leaf_generator_01", exact_type_name = True)


    simpleleaf_gen = geo.createNode("labs::tree_simple_leaf::1.0", "simpleleaf_01")

    # Connection Node
    branch_gen_01.setInput(0, trunk_gen, 0)
    branch_gen_01.setInput(1, trunk_gen, 1)

    branch_gen_02.setInput(0, branch_gen_01, 0)
    branch_gen_02.setInput(1, branch_gen_01, 1)

    leaf_gen.setInput(0, branch_gen_02, 0)
    leaf_gen.setInput(1, branch_gen_02, 1)
    leaf_gen.setInput(2, simpleleaf_gen, 0)


    geo.layoutChildren()

    leaf_gen.setDisplayFlag(True)
    leaf_gen.setRenderFlag(True)


