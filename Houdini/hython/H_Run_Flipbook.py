from run_hou import get_hou
from H_Dataset import DATASET_DIR, load_manifest, save_manifest


def capture_trees():
    hou = get_hou()
    manifest = load_manifest(hou)
    scene = hou.ui.paneTabOfType(hou.paneTabType.SceneViewer)
    if scene is None:
        raise RuntimeError("Houdini에서 Scene View 탭을 열어주세요.")

    viewport = scene.curViewport()
    previous_camera = viewport.camera()
    settings = scene.flipbookSettings().stash()
    frame = hou.frame()
    settings.frameRange((frame, frame))
    settings.useResolution(True)
    settings.resolution((1280, 720))
    settings.outputZoom(100)
    settings.outputToMPlay(False)
    (DATASET_DIR / "image").mkdir(parents=True, exist_ok=True)

    # 이전 나무와 카메라의 표시가 사진에 겹치지 않게 합니다.
    objects = [node for node in hou.node("/obj").children() if node.type().name() in ("geo", "cam")]
    visibility = [(node, node.isDisplayFlagSet()) for node in objects]
    try:
        for sample in manifest["samples"]:
            camera = hou.node(sample.get("camera_path", ""))
            if camera is None:
                raise RuntimeError("카메라 정보가 없습니다. H_PlaceCamera.py를 먼저 실행하세요.")
            image_path = DATASET_DIR / sample["image_path"]
            # 기존 학습 이미지를 덮어쓰지 않고 새 파일명을 사용합니다.
            number = 2
            while image_path.exists():
                image_path = DATASET_DIR / "image" / f"{camera.name()}_{number}.png"
                number += 1
            sample["image_path"] = image_path.relative_to(DATASET_DIR).as_posix()
            sample["captured"] = False

            for node in objects:
                node.setDisplayFlag(node.path() == sample["node_path"])
            viewport.setCamera(camera)
            settings.output(str(image_path))
            scene.flipbook(viewport, settings)
            if not image_path.is_file() or image_path.stat().st_size == 0:
                raise RuntimeError(f"이미지가 저장되지 않았습니다: {image_path}")

            sample["frame"] = frame
            sample["captured"] = True
            save_manifest(hou, manifest)
            print(f"이미지 저장: {image_path}")
    finally:
        for node, displayed in visibility:
            node.setDisplayFlag(displayed)
        viewport.setCamera(previous_camera)


if __name__ == "__main__":
    capture_trees()
