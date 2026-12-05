
import csv
# 파일이나 폴더 경로를 객체로 다루는 Path 클래스를 가져오는 코드
from pathlib import Path
from run_hou import get_hou

# 현재 Houdini 연결
hou = get_hou()

# 프로젝트 폴더
ROOT = Path(__file__).resolve().parents[2]

IMAGE_DIR = ROOT / "datasets" / "images"
CSV_PATH = ROOT / "datasets" / "parameters.csv"

IMAGE_DIR.mkdir(parents=True, exist_ok=True)

# 이미지 파일명과 실제 Houdini 나무 연결
# 현재 PNG가 TREE_A에서 생성된 경우
tree_images = {
    "TREE_A": "TREE_A_002.png",
    "TREE_B": "TREE_B_002.png",
    "TREE_C" : "TREE_C_002.png"
}

rows = []

for tree_name, image_name in tree_images.items():

    # 1. Houdini Geometry 노드 가져오기
    geo = hou.node(f"/obj/{tree_name}")

    if geo is None:
        raise RuntimeError(f"노드를 찾지 못했습니다: {tree_name}")

    # 2. Labs Tree 노드 검색
    trunk = next(
        (
            node for node in geo.children()
            if "tree_trunk_generator" in node.type().name()
        ),
        None
    )

    branches = next(
        (
            node for node in geo.children()
            if "tree_branch_generator" in node.type().name()
        ),
        None
    )

    if trunk is None or branches is None:
        raise RuntimeError(f"Tree Generator 노드가 없습니다: {tree_name}")

    # 3. 이미지 존재 여부 확인
    image_path = IMAGE_DIR / image_name

    if not image_path.is_file():
        raise FileNotFoundError(f"이미지가 없습니다: {image_path}")

    # 4. 실제 파라미터 값 가져오기
    rows.append({
        "image": image_name,
        "tree_name": tree_name,
        "trunk_length": trunk.parm("trunk_length").eval(),
        "branch_length": branches.parm("lat_length").eval(),
        "branch_count": int(branches.parm("num_lat").eval())
    })

# 5. CSV 파일 생성
with CSV_PATH.open("w", newline="", encoding="utf-8-sig") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "image",
            "tree_name",
            "trunk_length",
            "branch_length",
            "branch_count"
        ]
    )

    writer.writeheader()
    writer.writerows(rows)

print("CSV 저장 완료!")
print("저장 경로:", CSV_PATH)
print("저장된 데이터 개수:", len(rows))
