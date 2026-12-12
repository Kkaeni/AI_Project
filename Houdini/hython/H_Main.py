from pathlib import Path # Path : 폴더와 파일의 경로를 다루는 도구
import subprocess # subprocess : 다른 프로그램을 실행하는 기능.
import sys # sys : 현재 실행 중인 Python의 정보를 가져오는 기능


script_names = [
    "H_TreeGenerator.py",
    "H_PlaceCamera.py",
    "H_Run_Flipbook.py",
    "H_ExportCSV.py"
]

# 폴더 위치 구하기
base_dir = Path(__file__).resolve().parent
# __file__ : 현재 코드가 들어 있는 파일 여기서는 H_Main.py의 경로
# Path(__file__) : 그 경로를 다루기 위한 Path 객체 만들기.
# .resolve() : 절대 경로로 정리하기
# .parent : 파일이 들어 있는 상위 폴더 가져오기

for script_name in script_names:
    script_path = base_dir / script_name
    print(f"실행할 파일 : {script_path}")
    subprocess.run([sys.executable, str(script_path)], check = True)
