
from pathlib import Path
import csv
from run_hou import get_hou

# 현재 연결된 Houdini
hou = get_hou()

# 프로젝트 폴더
ROOT = Path(__file__).resolve().parents[1]
IMAGE_DIR = ROOT / "datasets" / "images"
CSV_PATH = ROOT / "datasets" / "parameters.csv"

IMAGE_DIR.mkdir(parents=True, exist_ok=True)

# 처음에는 TREE_A만 확인
TREE_NAMES = ("TREE_A",)

# 첫 번째 테스트가 성공하면 다음으로 변경
# TREE_NAMES = ("TREE_A", "TREE_B", "TREE_C")

RESOLUTION = 512

# 열린 Houdini GUI 확인
if not hou.isUIAvailable():
    raise RuntimeError(
        "Flipbook은 열린 Houdini GUI에서 실행해야 합니다."
    )

scene = hou.ui.paneTabOfType(
    hou.paneTabType.SceneViewer
)

if scene is None:
    raise RuntimeError("Scene Viewer를 찾을 수 없습니다.")

viewport = scene.curViewport()
obj = hou.node("/obj")

# 기존 나무와 바운딩 박스 수집
trees = []

for name in ("TREE_A", "TREE_B", "TREE_C"):
    geo = obj.node(name)

    if geo is None:
        raise RuntimeError(f"나무를 찾을 수 없습니다: {name}")

    output = geo.node("OUT_TREE")

    if output is None:
        raise RuntimeError(f"OUT_TREE가 없습니다: {name}")

    # Object 변환까지 반영한 월드 바운딩 박스
    bbox = output.geometry().boundingBox(
        geo.worldTransform()
    )

    trees.append((geo, bbox))

# 모든 나무에 동일한 카메라 배율 적용
max_extent = max(
    max(bbox.sizevec()[0], bbox.sizevec()[1])
    for geo, bbox in trees
)

ortho_width = max(1.0, max_extent * 1.3)

# 카메라 생성 또는 기존 카메라 재사용
camera = obj.node("TREEGEN_CAM")

if camera is None:
    camera = obj.createNode("cam", "TREEGEN_CAM")

# Orthographic 모드 설정
projection = camera.parm("projection")

ortho_token = next(
    (
        token for token in projection.menuItems()
        if "ortho" in token.lower()
    ),
    None
)

if ortho_token is None:
    raise RuntimeError("Orthographic 카메라 옵션이 없습니다.")

projection.set(ortho_token)
camera.parm("orthowidth").set(ortho_width)

# 카메라는 -Z를 바라보고 Y축이 위쪽
camera.parmTuple("r").set((0, 0, 0))

# 기존 뷰포트 카메라 기억
previous_camera = viewport.camera()

rows = []

try:
    for geo, bbox in trees:

        if geo.name() not in TREE_NAMES:
            continue

        center = bbox.center()

        # 나무 정면을 향하도록 카메라 배치
        camera.parmTuple("t").set((
            center[0],
            center[1],
            bbox.maxvec()[2] + max(30.0, ortho_width * 2)
        ))

        viewport.setCamera(camera)

        # Flipbook 설정 복사
        settings = scene.flipbookSettings().stash()

        # 현재 프레임 하나만 출력
        frame = int(hou.frame())
        settings.frameRange((frame, frame))

        # 512 x 512 PNG
        settings.useResolution(True)
        settings.resolution((RESOLUTION, RESOLUTION))
        settings.outputZoom(100)

        # 격자, 핸들, 가이드 제외
        settings.beautyPassOnly(True)
        settings.renderAllViewports(False)
        settings.cropOutMaskOverlay(True)

        # 해당 나무만 렌더링
        settings.visibleObjects(geo.path())

        # PNG 저장 경로
        image_path = IMAGE_DIR / f"{geo.name()}.png"

        settings.outputToMPlay(False)
        settings.output(image_path.as_posix())

        print(f"이미지 생성 시작: {geo.name()}")

        # 열린 Houdini 뷰포트에서 Flipbook 실행
        scene.flipbook(viewport, settings)

        # 이미지 저장 여부 확인
        if not image_path.is_file():
            raise RuntimeError(
                f"PNG 저장을 확인하지 못했습니다: {image_path}"
            )

        # 실제 Labs 파라미터 읽기
        trunk = next(
            node for node in geo.children()
            if "tree_trunk_generator" in node.type().name()
        )

        branches = next(
            node for node in geo.children()
            if "tree_branch_generator" in node.type().name()
        )

        rows.append({
            "image": image_path.name,
            "trunk_length": trunk.parm("trunk_length").eval(),
            "branch_length": branches.parm("lat_length").eval(),
            "branch_count": int(branches.parm("num_lat").eval()),
            "ortho_width": ortho_width
        })

        print(f"저장 완료: {image_path}")

finally:
    # 원래 뷰포트 시점으로 복원
    if previous_camera is not None:
        viewport.setCamera(previous_camera)
    else:
        viewport.useDefaultCamera()

# PNG가 생성된 나무만 CSV에 기록
with CSV_PATH.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "image",
            "trunk_length",
            "branch_length",
            "branch_count",
            "ortho_width"
        ]
    )
    writer.writeheader()
    writer.writerows(rows)

print("데이터셋 CSV:", CSV_PATH)
print("완료된 이미지 수:", len(rows))
