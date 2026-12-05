r"""VSCode에서 실행: 나무 생성 → 카메라 생성 → Flipbook 저장 → CSV 기록 → 정리.

이미지: datasets/images, 파라미터: datasets/images/parameters/parameters.csv (촬영할 때마다 추가)

Houdini의 Python Shell에서 한 번 실행해 두세요.
    import hrpyc
    hrpyc.start_server(port=9090)

프로젝트 폴더의 PowerShell에서 실행:
    .\.venv\Scripts\python.exe .\houdini\hython\generate_and_capture_trees.py
"""

import csv
from pathlib import Path
import random
from run_hou import get_hou

# 이 파일은 TreeGenAI/houdini/hython에 있으므로 parents[2]가 프로젝트 폴더입니다.
ROOT = Path(__file__).resolve().parents[2]
IMAGE_DIR = ROOT / "datasets" / "images"
CSV_PATH = ROOT / "datasets" / "parameters.csv"
RESOLUTION = 512

# 이 목록에 설정을 추가하면 촬영할 나무가 늘어납니다.
# seed를 지정하지 않으면 0~100 사이에서 무작위로 선택합니다.
tree_presets = [
    {"name": "TREE_A", "trunk_length": 10.0, "branch_length": 0.8, "branch_count": 8},
    {"name": "TREE_B", "trunk_length": 15.0, "branch_length": 1.5, "branch_count": 12},
    {"name": "TREE_C", "trunk_length": 7.0, "branch_length": 2.0, "branch_count": 5},
]


def next_image_path(name):
    """재실행하면 TREE_A_001.png처럼 새 이름으로 저장합니다."""
    # 이미지를 따로 지웠어도 기존 CSV의 파일명과 중복되지 않게 합니다.
    recorded_images = set()
    if CSV_PATH.is_file():
        with CSV_PATH.open(newline="", encoding="utf-8-sig") as file:
            recorded_images = {row["image"] for row in csv.DictReader(file)}
    path = IMAGE_DIR / f"{name}.png"
    number = 1
    while path.exists() or path.name in recorded_images:
        path = IMAGE_DIR / f"{name}_{number:03d}.png"
        number += 1
    return path


def generate_and_capture():
    """열린 Houdini의 메인 스레드에서 생성과 Flipbook 촬영을 진행합니다."""
    import hou

    if not hou.isUIAvailable():
        raise RuntimeError("Flipbook 촬영에는 열린 Houdini GUI가 필요합니다.")

    scene = hou.ui.paneTabOfType(hou.paneTabType.SceneViewer)
    if scene is None:
        raise RuntimeError("Houdini에서 Scene View 탭을 열어 주세요.")

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    obj = hou.node("/obj")
    viewport = scene.curViewport()
    previous_pwd = scene.pwd()
    previous_camera = viewport.camera()
    previous_view = viewport.defaultCamera().stash()
    previous_lock = viewport.isCameraLockedToView()
    saved_images = []

    try:
        viewport.lockCameraToView(False)
        scene.setPwd(obj)

        for config in tree_presets:
            geo = None
            camera = None
            try:
                # 1. 한 그루만 원점에 생성합니다. 기존 노드가 있으면 새 이름이 붙습니다.
                geo = obj.createNode("geo", node_name=config["name"])
                controller = geo.createNode("labs::tree_controller::1.1", exact_type_name=True)
                trunk = geo.createNode("labs::tree_trunk_generator::1.1", exact_type_name=True)
                branches = geo.createNode("labs::tree_branch_generator::1.2", exact_type_name=True)
                output = geo.createNode("output", "OUT_TREE")

                seed = config.get("seed")
                if seed is None:
                    seed = random.randint(0, 100)
                controller.parm("seed").set(seed)

                trunk.setInput(1, controller, 0)
                trunk.parm("trunk_length").set(config["trunk_length"])
                branches.setInput(0, trunk, 0)
                branches.setInput(1, trunk, 1)
                branches.setParms({
                    "lat_length": config["branch_length"],
                    "num_lat": config["branch_count"],
                })
                output.setInput(0, branches)
                output.setDisplayFlag(True)
                output.setRenderFlag(True)

                for node in (controller, trunk, branches, output):
                    node.moveToGoodPosition(move_inputs=False, move_outputs=False)

                # 2. 실제 나무 크기를 구하고, 정면을 바라보는 카메라를 새로 만듭니다.
                geometry = output.geometry()
                if output.errors() or not geometry.points():
                    raise RuntimeError(f"나무 생성 실패: {geo.path()} {output.errors()}")
                bbox = geometry.boundingBox(geo.worldTransform())
                center = bbox.center()
                ortho_width = max(1.0, max(bbox.sizevec()[0], bbox.sizevec()[1]) * 1.3)

                camera = obj.createNode("cam", "TREE_CAPTURE_CAM")
                projection = camera.parm("projection")
                projection.set(next(token for token in projection.menuItems() if "ortho" in token.lower()))
                camera.setParms({
                    "orthowidth": ortho_width,
                    "resx": RESOLUTION,
                    "resy": RESOLUTION,
                    "aspect": 1.0,
                })
                camera.parmTuple("r").set((0, 0, 0))
                camera.parmTuple("t").set((
                    center[0], center[1],
                    bbox.maxvec()[2] + max(30.0, ortho_width * 2),
                ))
                camera.moveToGoodPosition()
                geo.moveToGoodPosition()
                viewport.setCamera(camera)

                # 3. 현재 나무만 한 프레임 Flipbook으로 촬영합니다.
                image_path = next_image_path(config["name"])
                settings = scene.flipbookSettings().stash()
                frame = hou.frame()
                settings.frameRange((frame, frame))
                settings.frameIncrement(1)
                settings.scopeChannelKeyframesOnly(False)
                settings.useResolution(True)
                settings.resolution((RESOLUTION, RESOLUTION))
                settings.outputZoom(100)
                settings.useSheetSize(False)
                settings.useMotionBlur(False)
                settings.initializeSimulations(False)
                settings.beautyPassOnly(True)
                settings.renderAllViewports(False)
                settings.cropOutMaskOverlay(True)
                settings.visibleObjects(geo.path())
                settings.outputToMPlay(False)
                settings.output(image_path.as_posix())

                print(f"Flipbook 촬영: {config['name']} (seed={seed})", flush=True)
                scene.flipbook(viewport, settings)

                if not image_path.is_file() or image_path.stat().st_size == 0:
                    raise RuntimeError(f"PNG 저장을 확인하지 못했습니다: {image_path}")

                # 4. 나무를 지우기 전에 실제 파라미터를 CSV에 한 줄씩 추가합니다.
                row = {
                    "image": image_path.name,
                    "tree_name": config["name"],
                    "seed": controller.parm("seed").evalAsInt(),
                    "trunk_length": trunk.parm("trunk_length").eval(),
                    "branch_length": branches.parm("lat_length").eval(),
                    "branch_count": branches.parm("num_lat").evalAsInt(),
                    "ortho_width": ortho_width,
                }
                write_header = not CSV_PATH.exists() or CSV_PATH.stat().st_size == 0
                with CSV_PATH.open("a", newline="", encoding="utf-8") as file:
                    writer = csv.DictWriter(file, fieldnames=list(row))
                    if write_header:
                        writer.writeheader()
                    writer.writerow(row)
                saved_images.append(str(image_path))
                print(f"저장 완료: {image_path}", flush=True)

            finally:
                # 5. 이번 반복에서 만든 나무와 카메라를 지운 후 다음 나무로 넘어갑니다.
                viewport.useDefaultCamera()
                if camera is not None:
                    camera.destroy()
                if geo is not None:
                    geo.destroy()

    finally:
        # 촬영 전의 뷰포트와 카메라로 돌아갑니다.
        scene.setPwd(previous_pwd)
        viewport.useDefaultCamera()
        viewport.setDefaultCamera(previous_view)
        if previous_camera is not None:
            viewport.setCamera(previous_camera)
        viewport.lockCameraToView(previous_lock)

    return saved_images


if __name__ == "__main__":
    import run_hou

    hou = run_hou.get_hou()
    connection = run_hou._connection
    # Flipbook은 Houdini의 UI 기능이므로, 이 파일의 함수를 Houdini 안에서 실행합니다.
    connection._config["sync_request_timeout"] = None
    remote_script = connection.modules.runpy.run_path(str(Path(__file__).resolve()))
    images = connection.modules.hdefereval.executeInMainThreadWithResult(
        remote_script["generate_and_capture"]
    )
    print(f"완료: {len(images)}장의 이미지를 저장했습니다.")
    for image in images:
        print(image)
    print(f"파라미터 CSV: {CSV_PATH}")
