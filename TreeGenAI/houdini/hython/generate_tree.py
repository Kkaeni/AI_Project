
from run_hou import get_hou
import random
hou = get_hou()


 
# 나무의 형태를 결정하는 파라미터
tree_presets = [
    {
        "name": "TREE_A",
        "trunk_length": 10.0,
        "branch_length": 0.8,
        "branch_count": 8
    },
    {
        "name": "TREE_B",
        "trunk_length": 15.0,
        "branch_length": 1.5,
        "branch_count": 12
    },
    {
        "name": "TREE_C",
        "trunk_length": 7.0,
        "branch_length": 2.0,
        "branch_count": 5
    }
]

for i, config in enumerate(tree_presets):

    # Geometry 컨테이너 생성
    geo = hou.node("/obj").createNode(
        "geo",
        node_name=config["name"]

    )

    # 겹치지 않도록 나무를 X축 방향으로 배치
    geo.parmTuple("t").set((i * 20.0, 0, 0))

    # Labs Tree 노드 생성
    controller = geo.createNode(
        "labs::tree_controller::1.1",
        exact_type_name=True
    )

    trunk = geo.createNode(
        "labs::tree_trunk_generator::1.1",
        exact_type_name=True
    )

    branches = geo.createNode(
        "labs::tree_branch_generator::1.2",
        exact_type_name=True
    )

    output = geo.createNode("output", "OUT_TREE")

    #Tree Controller의 Randomize 값 설정
    seed = random.randint(0,100)
    controller.parm("seed").set(seed)

    # 줄기 설정
    trunk.setInput(1, controller, 0)
    trunk.parm("trunk_length").set(
        config["trunk_length"]
    )

    # 가지 설정
    branches.setInput(0, trunk, 0)
    branches.setInput(1, trunk, 1)

    branches.setParms({
        "lat_length": config["branch_length"],
        "num_lat": config["branch_count"]
    })

    # 출력 연결
    output.setInput(0, branches)
    output.setDisplayFlag(True)
    output.setRenderFlag(True)

    # 노드 정렬
    for node in (trunk, branches, output):
        node.moveToGoodPosition(
            move_inputs=False,
            move_outputs=False
        )

    print(f"생성 완료: {geo.path()}")

    
