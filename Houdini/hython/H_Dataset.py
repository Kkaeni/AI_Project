"""나무 생성 → 카메라 → 촬영 → CSV 사이에서 같은 샘플 정보를 전달합니다."""
import json
from pathlib import Path


DATASET_DIR = Path(__file__).resolve().parents[2] / "datasets"
MANIFEST_KEY = "tree_dataset_manifest"


def save_manifest(hou, manifest):
    # 현재 열려 있는 Houdini의 /obj에 문자열로 보관합니다.
    hou.node("/obj").setUserData(MANIFEST_KEY, json.dumps(manifest, ensure_ascii=False))


def load_manifest(hou):
    text = hou.node("/obj").userData(MANIFEST_KEY)
    if not text:
        raise RuntimeError("샘플 정보가 없습니다. H_Main.py 또는 H_TreeGenerator.py를 먼저 실행하세요.")
    manifest = json.loads(text)
    if not manifest.get("samples"):
        raise RuntimeError("저장할 나무가 없습니다.")
    return manifest
