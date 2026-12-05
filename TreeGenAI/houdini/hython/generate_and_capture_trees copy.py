
import csv
from pathlib import Path
import random


# ==================================================
# 1. 프로젝트 경로 설정
# ==================================================

ROOT = Path(__file__).resolve().parents[2]

IMAGE_DIR = ROOT / "datasets" / "images"
CSV_PATH = ROOT / "datasets" / "parameters.csv"

RESOLUTION = 512


# ==================================================
# 2. 나무 프리셋 설정
# ==================================================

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
    },
]


# ==================================================
# 3. VSCode에서 Houdini 연결
# ==================================================

if __name__ == "__main__":

    import run_hou
    from run_hou import get_hou

    # 기존 run_hou.py를 사용하여 Houdini 연결
    hou = get_hou()

    # RPC 연결 객체 가져오기
    connection = run_hou._connection

    # 작업 시간 제한 해제
    connection._config["sync_request_timeout"] = None

    # 현재 실행 중인 Python 파일의 절대 경로
    script_path = str(Path(__file__).resolve())

    # Houdini의 메인 스레드에서 현재 파일 실행
    result = connection.modules.hdefereval.executeInMainThreadWithResult(
        connection.modules.runpy.run_path,
        script_path,
        run_name="__houdini_capture__"
    )

    # 저장된 이미지 목록 가져오기
    saved_images = result["saved_images"]

    print(f"완료: {len(saved_images)}장의 이미지를 저장했습니다.")

    for image in saved_images:
        print(image)

    print(f"파라미터 CSV: {CSV_PATH}")


# ==================================================
# 4. Houdini 내부에서 실행
# ==================================================

elif __name__ == "__houdini_capture__":

    import hou

    # Houdini GUI 확인
    if not hou.isUIAvailable():
        raise RuntimeError("Houdini GUI가 필요합니다.")

    # Scene View 가져오기
    scene = hou.ui.paneTabOfType(
        hou.paneTabType.SceneViewer
    )

    if scene is None:
        raise RuntimeError("Scene View를 열어 주세요.")


    # ==================================================
    # 5. 이미지 및 CSV 폴더 생성
    # ==================================================

    IMAGE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    CSV_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )


    # ==================================================
    # 6. 기존 Houdini 상태 저장
    # ==================================================

    obj = hou.node("/obj")

    viewport = scene.curViewport()

    # 기존 노드 경로
    previous_pwd = scene.pwd()

    # 기존 카메라
    previous_camera = viewport.camera()

    # 기존 뷰포트 카메라 정보
    previous_view = viewport.defaultCamera().stash()

    # 기존 카메라 Lock 상태
    previous_lock = viewport.isCameraLockedToView()

    # 저장된 이미지 경로를 기록할 리스트
    saved_images = []


    try:

        # 카메라 Lock 해제
        viewport.lockCameraToView(False)

        # Scene View를 /obj로 이동
        scene.setPwd(obj)


        # ==================================================
        # 7. 나무 프리셋 반복
        # ==================================================

        for config in tree_presets:

            geo = None
            camera = None

            try:

                # ------------------------------------------
                # 7-1. 나무 파라미터 가져오기
                # ------------------------------------------

                name = config["name"]
                trunk_length = config["trunk_length"]
                branch_length = config["branch_length"]
                branch_count = config["branch_count"]

                seed = config.get("seed")

                # Seed가 없다면 무작위 생성
                if seed is None:
                    seed = random.randint(0, 100)

                print(f"나무 생성 시작: {name}")


                # ------------------------------------------
                # 7-2. Geometry 노드 생성
                # ------------------------------------------

                geo = obj.createNode(
                    "geo",
                    node_name=name
                )


                # ------------------------------------------
                # 7-3. Tree Generator 노드 생성
                # ------------------------------------------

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

                output = geo.createNode(
                    "output",
                    "OUT_TREE"
                )


                # ------------------------------------------
                # 7-4. 노드 연결
                # ------------------------------------------

                trunk.setInput(1, controller, 0)

                branches.setInput(0, trunk, 0)
                branches.setInput(1, trunk, 1)

                output.setInput(0, branches)


                # ------------------------------------------
                # 7-5. 파라미터 설정
                # ------------------------------------------

                controller.parm("seed").set(seed)

                trunk.parm("trunk_length").set(
                    trunk_length
                )

                branches.parm("lat_length").set(
                    branch_length
                )

                branches.parm("num_lat").set(
                    branch_count
                )


                # ------------------------------------------
                # 7-6. Display / Render Flag 설정
                # ------------------------------------------

                output.setDisplayFlag(True)
                output.setRenderFlag(True)


                # ------------------------------------------
                # 7-7. 노드 위치 정리
                # ------------------------------------------

                nodes = [
                    controller,
                    trunk,
                    branches,
                    output
                ]

                for node in nodes:

                    node.moveToGoodPosition(
                        move_inputs=False,
                        move_outputs=False
                    )


                # ==================================================
                # 8. 나무 Bounding Box 계산
                # ==================================================

                geometry = output.geometry()

                # Geometry 생성 여부 확인
                if output.errors() or not geometry.points():

                    raise RuntimeError(
                        f"나무 생성 실패: {geo.path()} "
                        f"{output.errors()}"
                    )

                # 월드 공간 기준 Bounding Box
                bbox = geometry.boundingBox(
                    geo.worldTransform()
                )

                # Bounding Box 중심 좌표
                center = bbox.center()

                center_x = center[0]
                center_y = center[1]
                center_z = center[2]

                # Bounding Box 크기
                size = bbox.sizevec()

                size_x = size[0]
                size_y = size[1]
                size_z = size[2]

                # 가로와 세로 중 큰 값 선택
                max_size = max(size_x, size_y)

                # 나무 주변에 30% 여백 추가
                ortho_width = max_size * 1.3

                # 최소 카메라 폭 설정
                ortho_width = max(1.0, ortho_width)


                # ==================================================
                # 9. 촬영용 카메라 생성
                # ==================================================

                camera = obj.createNode(
                    "cam",
                    "TREE_CAPTURE_CAM"
                )


                # ------------------------------------------
                # 9-1. Orthographic 설정
                # ------------------------------------------

                projection = camera.parm("projection")

                projection_items = projection.menuItems()

                for token in projection_items:

                    if "ortho" in token.lower():

                        projection.set(token)

                        break

                else:

                    raise RuntimeError(
                        "Orthographic 설정을 찾지 못했습니다."
                    )


                # ------------------------------------------
                # 9-2. 카메라 파라미터 설정
                # ------------------------------------------

                camera.parm("orthowidth").set(
                    ortho_width
                )

                camera.parm("resx").set(RESOLUTION)
                camera.parm("resy").set(RESOLUTION)

                camera.parm("aspect").set(1.0)


                # ------------------------------------------
                # 9-3. 카메라 Rotation 설정
                # ------------------------------------------

                camera.parmTuple("r").set(
                    (0, 0, 0)
                )


                # ------------------------------------------
                # 9-4. 카메라 위치 계산
                # ------------------------------------------

                camera_distance = max(
                    30.0,
                    ortho_width * 2
                )

                camera_x = center_x
                camera_y = center_y

                camera_z = (
                    bbox.maxvec()[2]
                    + camera_distance
                )

                camera.parmTuple("t").set(
                    (
                        camera_x,
                        camera_y,
                        camera_z
                    )
                )

                camera.moveToGoodPosition()
                geo.moveToGoodPosition()

                # 뷰포트에 카메라 적용
                viewport.setCamera(camera)


                # ==================================================
                # 10. 이미지 저장 경로 설정
                # ==================================================

                # 기존 이미지 이름을 저장할 Set
                recorded_images = set()

                # 기존 CSV 파일이 존재하는지 확인
                if CSV_PATH.is_file():

                    with CSV_PATH.open(
                        newline="",
                        encoding="utf-8-sig"
                    ) as file:

                        reader = csv.DictReader(file)

                        for row in reader:

                            recorded_images.add(
                                row["image"]
                            )

                # 기본 이미지 파일 경로
                image_path = IMAGE_DIR / f"{name}.png"

                number = 1


                # ------------------------------------------
                # 10-1. 이미지 이름 중복 방지
                # ------------------------------------------

                while (
                    image_path.exists()
                    or image_path.name in recorded_images
                ):

                    image_path = (
                        IMAGE_DIR
                        / f"{name}_{number:03d}.png"
                    )

                    number += 1


                # ==================================================
                # 11. Flipbook 설정
                # ==================================================

                settings = scene.flipbookSettings().stash()

                # 현재 프레임 가져오기
                frame = hou.frame()

                # 현재 프레임만 촬영
                settings.frameRange(
                    (frame, frame)
                )

                settings.frameIncrement(1)

                settings.scopeChannelKeyframesOnly(False)


                # ------------------------------------------
                # 11-1. 해상도 설정
                # ------------------------------------------

                settings.useResolution(True)

                settings.resolution(
                    (RESOLUTION, RESOLUTION)
                )

                settings.outputZoom(100)


                # ------------------------------------------
                # 11-2. 기타 촬영 설정
                # ------------------------------------------

                settings.useSheetSize(False)

                settings.useMotionBlur(False)

                settings.initializeSimulations(False)

                settings.beautyPassOnly(True)

                settings.renderAllViewports(False)

                settings.cropOutMaskOverlay(True)


                # ------------------------------------------
                # 11-3. 현재 나무만 촬영
                # ------------------------------------------

                settings.visibleObjects(
                    geo.path()
                )

                settings.outputToMPlay(False)

                settings.output(
                    image_path.as_posix()
                )


                # ==================================================
                # 12. Flipbook 실행
                # ==================================================

                print(
                    f"Flipbook 촬영: {name} (seed={seed})",
                    flush=True
                )

                scene.flipbook(
                    viewport,
                    settings
                )


                # ------------------------------------------
                # 12-1. 이미지 저장 여부 확인
                # ------------------------------------------

                if not image_path.is_file():

                    raise RuntimeError(
                        f"이미지 저장 실패: {image_path}"
                    )

                if image_path.stat().st_size == 0:

                    raise RuntimeError(
                        f"이미지 파일이 비어 있습니다: {image_path}"
                    )


                # ==================================================
                # 13. 실제 나무 파라미터 가져오기
                # ==================================================

                actual_seed = controller.parm(
                    "seed"
                ).evalAsInt()

                actual_trunk_length = trunk.parm(
                    "trunk_length"
                ).eval()

                actual_branch_length = branches.parm(
                    "lat_length"
                ).eval()

                actual_branch_count = branches.parm(
                    "num_lat"
                ).evalAsInt()


                # ------------------------------------------
                # 13-1. CSV에 기록할 딕셔너리 생성
                # ------------------------------------------

                row = {
                    "image": image_path.name,
                    "tree_name": name,
                    "seed": actual_seed,
                    "trunk_length": actual_trunk_length,
                    "branch_length": actual_branch_length,
                    "branch_count": actual_branch_count,
                    "ortho_width": ortho_width
                }


                # ------------------------------------------
                # 13-2. CSV 헤더 생성 여부 확인
                # ------------------------------------------

                write_header = False

                if not CSV_PATH.exists():

                    write_header = True

                elif CSV_PATH.stat().st_size == 0:

                    write_header = True


                # ------------------------------------------
                # 13-3. CSV 파일에 데이터 기록
                # ------------------------------------------

                with CSV_PATH.open(
                    "a",
                    newline="",
                    encoding="utf-8"
                ) as file:

                    writer = csv.DictWriter(
                        file,
                        fieldnames=list(row)
                    )

                    if write_header:

                        writer.writeheader()

                    writer.writerow(row)


                # ------------------------------------------
                # 13-4. 저장된 이미지 경로 기록
                # ------------------------------------------

                saved_images.append(
                    str(image_path)
                )

                print(
                    f"저장 완료: {image_path}",
                    flush=True
                )


            # ==================================================
            # 14. 생성한 카메라 및 나무 삭제
            # ==================================================

            finally:

                viewport.useDefaultCamera()

                if camera is not None:

                    camera.destroy()

                if geo is not None:

                    geo.destroy()


    # ==================================================
    # 15. 기존 Houdini 상태 복구
    # ==================================================

    finally:

        scene.setPwd(previous_pwd)

        viewport.useDefaultCamera()

        viewport.setDefaultCamera(
            previous_view
        )

        if previous_camera is not None:

            viewport.setCamera(
                previous_camera
            )

        viewport.lockCameraToView(
            previous_lock
        )
