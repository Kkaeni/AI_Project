from run_hou import get_hou

hou = get_hou()

obj = hou.node("/obj")


def createCamera():
    for node in obj.children():
        output = node.displayNode()
        geo = output.geometry()
        transform = node.worldTransform()

        bbox = geo.boundingBox(transform)
        center = bbox.center()
        size = bbox.sizevec()

        distance = 10.0
        #.maxvec()은 바운딩 박스의 최대값을 반환한다.
        camera_position = (center[0], center[1], bbox.maxvec()[2] + distance)
    
        camera = obj.createNode("cam")
        camera.parmTuple("t").set(camera_position)
    
        # 카메라 비율
        screen_ratio = 1280 / 720
        #나무의 크기를 가져오고 나무의 가로 비율을 카메라 비율과 곱한다. 이후 둘중 큰값을 사용
        required_width = max(size[0], size[1] * screen_ratio)
        # 위에서 구한 값 * focal length(50) / 거리 * 여유(1.1)
        aperture = required_width * 50 / distance * 1.1
    
        camera.parm("aperture").set(aperture)

    obj.layoutChildren()

    return camera

if __name__ == "__main__":
    gen_camera = createCamera()
