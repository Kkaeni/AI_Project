
from run_hou import get_hou

hou = get_hou()

print("연동 준비 완료:", hou.applicationVersionString())


# 나무의 형태를 결정하는 파라미터
tree_presets = [
    {
        "name": "TREE_A",
        "trunk_length": 10.0,
        "branch_length": 0.8,
        "branch_count": 8,
        "branch_length_2" : 0.7,
        "branch_count_2": 4
    }
]

for i, config in enumerate(tree_presets):
    # Geomety 컨테이너 생성
    obj = hou.node("/obj")
    gen_geo = obj.createNode("geo", node_name = config["name"])

    #Generate Tunk Generator 
    gen_trunk = gen_geo.createNode("labs::tree_trunk_generator::1.1","tree_trunk")
    gen_trunk.parm("trunk_length").set(config["trunk_length"])

    # Generate Fist Branch Generator
    gen_branch_01 = gen_geo.createNode("labs::tree_branch_generator::1.2")
    gen_branch_01.parm("lat_length").set(config["branch_length"])
    gen_branch_01.parm("num_lat").set(config["branch_count"])

    # Generate Sceond Branch Generator
    gen_branch_02 = gen_geo.createNode("labs::tree_branch_generator::1.2")
    gen_branch_02.parm("lat_length").set(config["branch_length_2"])
    gen_branch_02.parm("num_lat").set(config["branch_count_2"])

    # Generate Leaf Generator
    gen_leaf_gen = gen_geo.createNode("labs::tree_leaf_generator::1.0")
    #generate simple leaf (temp)
    gen_simple_leaf = gen_geo.createNode("labs::tree_simple_leaf::1.0")

    # Connection Node
    gen_branch_01.setInput(0,gen_trunk,0)
    gen_branch_01.setInput(1,gen_trunk,1)

    gen_branch_02.setInput(0,gen_branch_01,0)
    gen_branch_02.setInput(1,gen_branch_01,1)

    gen_leaf_gen.setInput(0,gen_branch_02,0)
    gen_leaf_gen.setInput(1,gen_branch_02,1)
    gen_leaf_gen.setInput(2,gen_simple_leaf,0)

    print("\n=== Branch 02 정보 ===")

    print("노드 경로:", gen_branch_02.path())
    print("가지 길이:", gen_branch_02.parm("lat_length").eval())
    print("가지 개수:", gen_branch_02.parm("num_lat").eval())

    # 길이와 관련된 추가 파라미터 확인
    for parm in gen_branch_02.parms():
        label = parm.description()

        if any(word in label.lower() for word in (
            "length", "inherit", "tolerance"
        )):
            try:
                print(parm.name(), "|", label, "=", parm.eval())
            except Exception:
                print(parm.name(), "|", label, "= 특수 파라미터")
        
    # 노드 활성화
    '''
    ex_code
    branches.setDisplayFlag(True)   # 파란색 Display Flag 활성화
    branches.setRenderFlag(True)    # 렌더링 출력 노드로 설정
    '''

    gen_leaf_gen.setDisplayFlag(True)
    gen_leaf_gen.setDisplayFlag(True)

    # 노드 정리
    obj.layoutChildren()
    gen_geo.layoutChildren()


    