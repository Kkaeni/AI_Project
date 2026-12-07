from run_hou import get_hou

hou = get_hou()

# Scene -> Flipbook 설정 가져오기 -> 설정 복사하기 -> 결과를 settings 변수에 저장

# hou.ui.paneTabOfType() 지정한 종류의 탭을 찾는 함수
    # hou.ui -> Houdini 화면을 다루는 기능 모음
    # paneTabOfType() -> 지정한 종류의 탭 찾기
    # hou.paneTabType.SceneViewer -> "Scene View 종류의 탭을 찾아줘" 라는 조건
# (hou.paneTabType.SceneViewer)는 탭 종류를 나태내는 값
scene = hou.ui.paneTabOfType(hou.paneTabType.SceneViewer)
# curViewport() 현재 사용 중인 뷰포트를 가져오는 메서드
    #cur -> currunt, 현재
    # viewport -> 실제로 3D 장면이 보이는 화면 영역
viewport = scene.curViewport()

camera = hou.node("/obj/cam1")
#.setCamera(camera) 뷰포트가 그 카메라를 통해 장면을 보도록 변경
viewport.setCamera(camera)

settings = scene.flipbookSettings().stash()

image_path = rf"C:\Kkaeni_GIT\AI_Project\Gen_TreeAI\datasets\image\{camera.name()}.png"
print(f"path : {image_path}")
#hou.frame() : 현재 타임라인의 프레임 번호를 반환
frame = hou.frame()
#settings.frameRange((frame,frame)) 시작 끝 프레임을 현재 프레임으로 지정
settings.frameRange((frame,frame))
#.useResolution(True) 직접 지정한 출력 해상도를 사용하도록 설정
settings.useResolution(True)
#.resolution((1280,720)) 출력 해상도를 가로, 세로 720으로 지정
#바깥 괄호 : 메서드를 호출하는 괄호
#안쪽 (1280,720) : 두 숫자를 붂을 튜플 하나
settings.resolution((1280,720))
#.output(image) 촬영 결과를 저장할 파일 경로 지정
settings.output(image_path)
#.outputToMPlay(false) MPlay로 촬영 결과를 보내는 기능 그기
settings.outputToMPlay(False)

# 실제 촬영 시작
scene.flipbook(viewport,settings)

