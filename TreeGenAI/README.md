# TreeGenAI

2026-12-05에 `C:\AI_Project\TreeGenAI`에서 가져온 Houdini 나무 생성 프로젝트입니다. `.vscode`, `ai`, `datasets`, `houdini`, `models`, `main.py`를 포함하며 원본 파일의 내용은 유지했습니다. 빈 폴더의 `.gitkeep`은 Git에 폴더 구조를 남기기 위한 파일입니다.

## 포함된 파일

- `houdini/Hou_TreeGenAI.hiplc`: 작업 장면
- `houdini/backup/`: 장면 백업
- `houdini/hython/`: 나무 생성, 촬영, CSV 기록 및 연결 스크립트
- `datasets/`, `houdini/datasets/`: 현재 저장되어 있는 데이터와 이미지
- `.vscode/tasks.json`: `Houdini: Generate Tree` 실행 설정
- `requirements-environment.txt`: 기존 가상환경에 설치된 패키지의 버전 목록

`main.py`, `ai/model.py`, `ai/train.py`, `ai/predict.py`, `models/tree_model.pth`는 원본에서 0바이트인 준비용 파일입니다. 실행할 메인 프로그램이나 학습 완료 모델이 들어 있는 파일은 아닙니다.

## 1. 프로젝트 폴더 열기

집 컴퓨터에서 저장소를 받은 후 **이 `TreeGenAI` 폴더를 VS Code에서 열어주세요.** `.vscode/tasks.json`의 경로는 이 폴더를 기준으로 합니다.

아래 PowerShell 명령도 `AI_Project\TreeGenAI` 폴더에서 실행합니다. 준비물은 Git, Python 3.11, Houdini와 SideFX Labs입니다. 원본은 Houdini 22.0.508을 사용하며 스크립트에 지정된 Labs 노드 버전이 설치되어 있어야 합니다.

## 2. Houdini 작업용 가상환경 만들기

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\houdini\hython\requirements.txt
```

VS Code에서 Python 인터프리터를 `.venv\Scripts\python.exe`로 선택합니다. 위 명령들은 가상환경 활성화 없이도 사용할 수 있습니다.

약 3GB인 원본 `.venv`와 자동 생성 캐시는 Git에서 제외했습니다. 가상환경에는 컴퓨터별 경로가 포함되므로 새 컴퓨터에서 재생성합니다. [Python 공식 설명](https://docs.python.org/3/library/venv.html)

## 3. Houdini 연결 및 실행

Houdini에서 필요한 장면을 열고 **Python Shell**에서 다음을 실행합니다.

```python
import hrpyc
hrpyc.start_server(port=9090)
```

`houdini/hython/run_hou.py`에는 다음 설치 경로가 들어 있습니다.

```text
C:\Program Files\Side Effects Software\Houdini 22.0.508\houdini\python3.13libs
```

집 컴퓨터의 Houdini 설치 버전이나 위치가 다르면 그 컴퓨터의 실제 `houdini\python3.13libs` 경로에 맞춰 `HOUDINI_PY_PATH`를 조정해야 합니다. `run_hou.py`는 원본 내용 그대로 보관했습니다.

프로젝트 폴더의 PowerShell에서 나무 생성 스크립트를 실행합니다.

```powershell
.\.venv\Scripts\python.exe .\houdini\hython\generate_tree.py
```

또는 VS Code의 **Terminal → Run Task → Houdini: Generate Tree**를 사용합니다. 생성과 촬영을 함께 하는 기존 스크립트는 아래처럼 실행합니다.

```powershell
.\.venv\Scripts\python.exe .\houdini\hython\generate_and_capture_trees.py
```

스크립트를 실행하면 연결된 Houdini 장면에 노드를 생성하거나 촬영 결과를 기록합니다. `.hiplc` 파일은 호환되는 Houdini 라이선스로 열어야 합니다.

## 4. 기존 AI 패키지까지 복원할 때

`requirements-environment.txt`는 원본 가상환경에서 `pip freeze --local`로 읽은 패키지 목록입니다. 원본에는 `torch==2.14.1+cu130`이 설치되어 있었습니다.

**기존과 같은 CUDA 13.0용 PyTorch 환경을 설치할 때** 다음을 사용합니다. PyTorch의 CUDA 13.0 설치 인덱스는 [공식 이전 버전 안내](https://pytorch.org/get-started/previous-versions/)에서 확인할 수 있습니다.

```powershell
.\.venv\Scripts\python.exe -m pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu130
.\.venv\Scripts\python.exe -m pip install -r .\requirements-environment.txt
```

집 컴퓨터의 GPU·드라이버에 맞는 PyTorch 빌드가 다르면 전체 환경 복원 명령 대신 [공식 설치 안내](https://pytorch.org/get-started/locally/)에서 해당 환경을 선택하세요. Houdini 연결과 나무 생성만 사용할 때는 2번의 패키지 설치로 준비할 수 있습니다.

패키지 목록은 현재 설치 상태의 기록이며, 다른 컴퓨터에서의 설치 및 실행은 아직 검증하지 않았습니다.
