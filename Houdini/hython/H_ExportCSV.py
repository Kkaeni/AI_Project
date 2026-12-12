"""이미지 한 장과 생성 파라미터를 CSV 한 행으로 저장합니다."""
import csv
import os
import tempfile
from pathlib import Path

from H_Dataset import DATASET_DIR, load_manifest
from run_hou import get_hou


def make_rows(samples):
    rows = []
    for sample in samples:
        if not sample.get("captured"):
            raise RuntimeError(f"아직 촬영하지 않은 나무입니다: {sample['node_path']}")
        row = {
            "image_path": sample["image_path"],
            "tree_index": sample["tree_index"],
            "node_path": sample["node_path"],
            "camera_path": sample["camera_path"],
            "frame": sample["frame"],
            "branch_gen_count": sample["branch_gen_count"],
        }
        for name, value in sample["trunk"].items():
            column = name if name.startswith("trunk_") else f"trunk_{name}"
            row[column] = value
        # 가지 단계는 각자 다른 열을 사용합니다. 없는 단계의 값은 빈칸입니다.
        for index in range(max(4, len(sample["branches"]))):
            prefix = f"branch_{index + 1:02d}"
            active = index < len(sample["branches"])
            row[f"{prefix}_active"] = int(active)
            if active:
                row.update({f"{prefix}_{name}": value for name, value in sample["branches"][index].items()})
        row.update({f"leaf_{name}": value for name, value in sample["leaf"].items()})
        rows.append(row)
    return rows


def write_csv(samples, dataset_dir=DATASET_DIR):
    dataset_dir = Path(dataset_dir)
    rows = make_rows(samples)
    if not rows:
        raise RuntimeError("CSV로 저장할 샘플이 없습니다.")
    for row in rows:
        image_path = dataset_dir / row["image_path"]
        if not image_path.is_file() or image_path.stat().st_size == 0:
            raise RuntimeError(f"CSV에 연결할 이미지가 없습니다: {image_path}")

    csv_path = dataset_dir / "labels.csv"
    old_rows = []
    fieldnames = []
    if csv_path.exists():
        with csv_path.open("r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            fieldnames = reader.fieldnames or []
            if "image_path" not in fieldnames:
                raise RuntimeError(f"기존 CSV 형식이 다릅니다: {csv_path}")
            old_rows = list(reader)

    # 같은 이미지를 다시 내보내면 중복 행을 만들지 않고 해당 행만 갱신합니다.
    by_image = {row["image_path"]: row for row in old_rows}
    for row in rows:
        by_image[row["image_path"]] = row
        for name in row:
            if name not in fieldnames:
                fieldnames.append(name)

    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8-sig",
                                         dir=dataset_dir, suffix=".csv.tmp", delete=False) as file:
            temporary_path = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(by_image.values())
        os.replace(temporary_path, csv_path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()
    print(f"CSV 저장 완료: {csv_path} (이번 {len(rows)}행 / 전체 {len(by_image)}행)")
    return csv_path


if __name__ == "__main__":
    manifest = load_manifest(get_hou())
    write_csv(manifest["samples"])
