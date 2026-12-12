from run_hou import get_hou
import random
from H_Dataset import save_manifest

def make_trunk_params():
    trunk_params = {
        # General
        "seed": random.randint(0, 100),
        "trunk_length": random.uniform(5.0, 7.0),
        "rad": random.uniform(0.20, 0.30),
        # Line Noise
        "enable_line_noise": True,
        "line_noise_amount": random.uniform(0.03, 0.12),
        "line_noise_size": random.uniform(0.15, 0.35),
        "line_noise_amount2": 0.0,
        # Mesh Noise
        "enable_mesh_noise": True,
        "mesh_noise_amount": random.uniform(0.03, 0.08),
        "mesh_noise_offset": random.uniform(0.0, 10.0),
        "mesh_noise_rad": False,  # Offset을 직접 지정하므로 자동 랜덤은 끔
    }
    return trunk_params


def make_branch_param():
    # 키를 Houdini의 실제 파라미터 이름으로 쓰면 setParms()로 한 번에 적용할 수 있습니다.
    branch_params = {
        # General
        "seed": random.randint(0, 100),
        "num_lat": random.randint(10, 14),
        "lat_angle": random.uniform(50.0, 70.0),
        "lat_angle_var": random.uniform(3.0, 10.0),
        "rand_roll": random.uniform(10.0, 30.0),
        "lat_length": random.uniform(0.4, 0.8),
        # 추가: 길이 차이와 가지 굵기
        "lat_length_rand": random.uniform(0.05, 0.15),
        "radius_adjust": random.uniform(-0.30, -0.15),
        # 가지 배치: 137.5도 항목의 실제 값은 137입니다.
        "lat_phy_angle": 137,
        "lat_phy_pattern": 0,  # Alternate
        "angle_ramp_toggle": False,
        # Line Noise
        "enable_line_noise": True,
        "line_noise_amount": random.uniform(0.03, 0.10),
        "line_noise_size": random.uniform(0.15, 0.40),
        "line_noise_rand": True,
        # Mesh Noise
        "enable_mesh_noise": True,
        "mesh_noise_rand": True,
        "mesh_noise_amount": random.uniform(0.0, 0.01),
        "mesh_noise_rad": True,
    }
    return branch_params


def make_leaf_param():
    leaf_params = {
        "seed": random.randint(0, 100),
        "pack2": True,
        "num_lat": random.uniform(0.09, 0.15),  # 작을수록 잎이 촘촘함
        "lat_length": random.uniform(0.30, 0.45),
        "lat_length_rand": random.uniform(0.10, 0.25),
        # 추가: 잎의 방향
        "roll": random.uniform(70.0, 110.0),
        "pitch_angle": random.uniform(-15.0, 15.0),
        # 잎 랜덤 삭제
        "del_threshold" : random.uniform(0.0, 0.3)
    }
    return leaf_params


def make_simpleleaf_params():
    simpleleaf_params = {
        # 추가: 잎 한 장의 모양
        "dist": random.uniform(0.75, 1.0),
        "width": random.uniform(0.45, 0.65),
        "folding_amount": random.uniform(0.001, 0.006),
        "bend": random.uniform(-20.0, 10.0)
    }
    return simpleleaf_params


def Setting_Tree(geo, params, name, node_type):
    node = geo.createNode(node_type, name, exact_type_name = True)
    node.setParms(params)
    return node

def generate_trees(count=5, seed=None):
    # seed를 지정하면 같은 설정값을 다시 만들 수 있습니다.
    if seed is not None:
        random.seed(seed)

    hou = get_hou()
    obj = hou.node("/obj")
    new_row_y = min((node.position()[1] for node in obj.children()), default=0.0) - 4.0
    tree_params = []

    for i in range(count):
        # ===== 랜덤 설정 만들기 =====
        trunk_params = make_trunk_params()
        leaf_params = make_leaf_param()
        #simpleleaf_params = make_simpleleaf_params()

        # ===== 노드 생성 =====
        geo = obj.createNode("geo", f"TestGeo_{i + 1:02d}")
        geo.parm("tx").set(i * 20.0)
        trunk_gen = Setting_Tree(geo,trunk_params,"Tree_Trunk_Generator","labs::tree_trunk_generator::1.1")

        previous_node = trunk_gen
        branch_params_list = [] # 각 단계의 설정 보관

        branch_gen_count = random.randint(1,4)

        for j in range(branch_gen_count):
            branch_params = make_branch_param()
            if j == 0:
                first_branch_num = branch_params["num_lat"]

            # 기준 개수에서 단계마다 3개씩 감소
            branch_params["num_lat"] = max(2, first_branch_num - j * 3)
            branch_gen = Setting_Tree(geo,branch_params,f"branch_{j+1:02d}","labs::tree_branch_generator::1.2")

            # 새 branch node를 이전 노드에 연결
            branch_gen.setInput(0, previous_node, 0)
            branch_gen.setInput(1, previous_node, 1)

            previous_node = branch_gen
            # 노드에 실제 적용된 값을 기록합니다.
            branch_params_list.append({key: branch_gen.parm(key).eval() for key in branch_params})

        leaf_gen = Setting_Tree(geo,leaf_params,"tree_leaf_generator_01","labs::tree_leaf_generator::1.0")
        #simpleleaf_gen = Setting_Tree(geo,simpleleaf_params,"Simpleleaf_01","labs::tree_simple_leaf::1.0")

        # ===== 노드 연결 =====
        leaf_gen.setInput(0, previous_node, 0)
        leaf_gen.setInput(1, previous_node, 1)
        #leaf_gen.setInput(2, simpleleaf_gen, 0)

        geo.layoutChildren()
        leaf_gen.setDisplayFlag(True)
        leaf_gen.setRenderFlag(True)
        geo.setPosition((i * 5.0, new_row_y))

        # 같은 이름의 seed 등이 덮어써지지 않도록 부위별로 보관합니다.
        params = {"tree_index": i + 1, "node_path": geo.path()}
        params["trunk"] = {key: trunk_gen.parm(key).eval() for key in trunk_params}
        params["branches"] = branch_params_list
        params["leaf"] = {key: leaf_gen.parm(key).eval() for key in leaf_params}
        #params.update(simpleleaf_params)
        params["branch_gen_count"] = branch_gen_count
        tree_params.append(params)

    # subprocess가 종료되어도 다음 스크립트가 읽을 수 있게 Houdini에 보관합니다.
    save_manifest(hou, {"samples": tree_params})
    print(f"나무 {len(tree_params)}개 생성 완료")
    return tree_params


# import만 하면 실행되지 않고, 이 파일을 직접 실행할 때만 나무를 만듭니다.
if __name__ == "__main__":
    tree_params = generate_trees()
