from run_hou import get_hou
from H_Dataset import load_manifest, save_manifest


def place_cameras():
    hou = get_hou()
    obj = hou.node("/obj")
    manifest = load_manifest(hou)

    # 이번에 생성한 나무에만 카메라를 만듭니다.
    for sample in manifest["samples"]:
        node = hou.node(sample["node_path"])
        if node is None or node.displayNode() is None:
            raise RuntimeError(f"나무를 찾을 수 없습니다: {sample['node_path']}")
        output = node.displayNode()
        geo = output.geometry()
        if geo is None or output.errors():
            raise RuntimeError(f"나무 계산 실패: {output.path()} {output.errors()}")
        bbox = geo.boundingBox(node.worldTransform())
        center = bbox.center()
        size = bbox.sizevec()

        distance = 10.0
        camera = obj.createNode("cam")
        camera.parmTuple("t").set((center[0], center[1], bbox.maxvec()[2] + distance))
        screen_ratio = 1280 / 720
        required_width = max(size[0], size[1] * screen_ratio)
        aperture = required_width * 50 / distance * 1.1
        camera.parm("aperture").set(aperture)

        # 자동으로 붙은 실제 카메라 이름을 이미지 파일명과 연결합니다.
        sample["camera_path"] = camera.path()
        sample["image_path"] = f"image/{camera.name()}.png"
        sample.pop("captured", None)

    save_manifest(hou, manifest)
    print(f"카메라 {len(manifest['samples'])}개 생성 완료")


if __name__ == "__main__":
    place_cameras()
