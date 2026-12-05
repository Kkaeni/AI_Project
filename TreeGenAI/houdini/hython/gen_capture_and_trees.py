import csv
from pathlib import Path
import random

# 이 파일은 TreeGenAI/houdini/hython에 있으므로 parents[2]가 프로젝트 폴더입니다.
# ROOT - 프로젝트의 최상위 경로 
# __file__ = 현재 Python 파일의 경로
# .resolve() = 절대 경로로 변환
# .parents[2] = 현재 파일의 부모 폴더에서 세단계 위로 이동
ROOT = Path(__file__).resolve().parents[2]
IMAGE_DIR = ROOT / "datasets" / "images" # C:\AI_Project\TreeGenAI\datasets\images
CSV_PATH = ROOT / "datasets" / "parameters.csv" # C:\AI_Project\TreeGenAI\datasets\parameters.csv
RESOLUTION = 512 # 이미지 해상도

'''
print(f"ROOT: {ROOT}")
print(f"IMAGE_DIR: {IMAGE_DIR}")
print(f"CSV_PATH: {CSV_PATH}")
print(f"RESOLUTION: {RESOLUTION}")
'''

tree_presets = [
    {"name" : "TREE_A", "trunk_length" : 10.0, "branch_length" : 0.8, "branch_count" : 8},
    {"name" : "TREE_B", "trunk_length" : 15.0, "branch_length" : 1.5, "branch_count" : 12},
    {"name" : "TREE_C", "trunk_length" : 7.0, "branch_length" : 2.0, "branch_count" : 5},
]

