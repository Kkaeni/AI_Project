# AI_Project

Houdini 나무 생성과 Python 학습 프로젝트입니다.

| 폴더 | 내용 |
| --- | --- |
| [Houdini](Houdini/) | 기존에 작업하던 `H_TreeGenerator.py`, 연결 스크립트와 Houdini 장면 |
| [TreeGenAI](TreeGenAI/) | `C:\AI_Project\TreeGenAI`의 프로젝트 파일, 데이터, 이미지, 장면, 백업, VS Code 설정 |

## 집 컴퓨터에서 받기

Git과 Python 3.11을 설치한 뒤 PowerShell에서 실행합니다.

```powershell
git clone https://github.com/Kkaeni/AI_Project.git
cd AI_Project\TreeGenAI
```

GitHub의 **Code → Download ZIP**으로도 파일을 받을 수 있습니다. 이후 Git으로 변경 사항을 주고받으려면 `git clone`을 사용하세요.

가상환경 `.venv`와 자동 생성 캐시는 업로드에서 제외했습니다. Python 가상환경은 컴퓨터의 설치 경로를 포함하므로 각 컴퓨터에서 다시 만듭니다. [Python 공식 설명](https://docs.python.org/3/library/venv.html)

환경 설치와 실행 방법은 [TreeGenAI 실행 안내](TreeGenAI/README.md)를 참고하세요. Houdini와 SideFX Labs는 별도로 설치해야 합니다.

## 두 컴퓨터에서 이어서 작업하기

작업 전에는 저장소에서 `git pull`로 최신 변경을 받고, 작업을 마친 뒤에는 변경 내용을 확인하고 커밋·푸시합니다.

`TreeGenAI/`는 업로드 시점의 원본 폴더 복사본입니다. 이후 Git으로 관리할 작업은 복제한 저장소 안의 폴더를 VS Code에서 열어 진행하세요. 기존 `C:\AI_Project\TreeGenAI`를 수정하는 것만으로 이 저장소의 복사본이 자동 갱신되지는 않습니다.
