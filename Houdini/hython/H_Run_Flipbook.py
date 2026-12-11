from run_hou import get_hou

hou = get_hou()
obj = hou.node("/obj")

camera_list = []

for cam in obj.children():
    cam_type = cam.type().name()
    print(f"cam_type : {cam_type}")

    if cam_type == "cam":
        camera_list.append(cam)

if not camera_list:
    raise RuntimeError("/obj 아래에 촬영할 카메라가 없습니다.")

# 2. 촬영에 사용할 Scene Viewer와 Viewport 가져오기
scene = hou.ui.paneTabOfType(hou.paneTabType.SceneViewer)

if scene is None:
    raise RuntimeError("Houdini에서 Scene View 탭을 열어주세요.")

viewport = scene.curViewport()

# 3. 모든 카메라에 공통으로 사용할 Flipbook 설정
settings = scene.flipbookSettings().stash()

frame = hou.frame()
settings.frameRange((frame,frame))

settings.useResolution(True)
settings.resolution((1280,720))
settings.outputZoom(100)
settings.outputToMPlay(False)

for camera in camera_list:
    # 현재 카메라의 시점으로 화면 전환
    viewport.setCamera(camera)

    #현재 카메라 이름으로 저장 경로 만들기
    image_path = rf"C:\Kkaeni_GIT\AI_Project\Gen_TreeAI\datasets\image\{camera.name()}.png"

    #이번 촬영의 저장 경로 지정
    settings.output(image_path)
    print(f"촬영할 카메라 : {camera.name()}")
    print(f"저장 경로 : {image_path}")

    # 현재 카메라로 현재 프레임 한장 촬영
    scene.flipbook(viewport, settings)