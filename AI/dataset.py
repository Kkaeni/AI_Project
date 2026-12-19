import torch # Tensor 생성, 수학 연산, AI 학습
# torchvision = 이미지 처리와 컴퓨터 비전 관련 기능
# transforms = 이미지 크기 조절, 회전, Tensor 변환 등의 기능
from torchvision import transforms 
from torch.utils.data import Dataset, DataLoader

from PIL import Image # 이미지 관련 모듈

from pathlib import Path
# pathlib : 파일과 폴더의 경로를 다루는 파이썬 기본 모듈
# Path : 경로를 객체로 만들어 다루는 클래스
import csv # CSV 파일을 읽고 작성하는 파이썬 기본 모듈

base_dir = Path(__file__).resolve().parent.parent
csv_path = base_dir/"datasets"/"labels.csv"

class TreeDataset(Dataset):
    def __init__(self, csv_path):
        self.csv_path = Path(csv_path)
        
        self.transform = transforms.ToTensor()
        
        with open(self.csv_path, "r", encoding="utf-8-sig", newline = "") as file:
            reader = csv.DictReader(file)
            self.rows = list(reader)

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        row = self.rows[index]
        image_name = row["image_path"]
        image_path = self.csv_path.parent / image_name

        with Image.open(image_path) as image:
            image_tensor = self.transform(image)

        target_tensor = torch.tensor([
            float(row["trunk_length"]),
            float(row["trunk_rad"]),
            float(row["branch_gen_count"]),
            float(row["branch_01_num_lat"]),
            float(row["branch_01_lat_angle"]),
            float(row["branch_01_lat_length"]),
            float(row["leaf_lat_length"])
        ], dtype=torch.float32)

        return image_tensor, target_tensor

# 이 파일을 직접 실행할 때만 테스트
if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    csv_path = base_dir/"datasets"/"labels.csv"

    #데이터셋 객체 생성
    dataset = TreeDataset(csv_path)

    dataloader = DataLoader(
        # TreeSataset 객체
        dataset,
        # 가져올 Sample 개수
        batch_size = 2,
        # 데이터를 무작위로 섞을지 설정
        shuffle = False,
        # 데이터를 불러올 별도 작업 프로세스 개수
        new_workers = 0
    )

    for images, targets in dataloader:
        print(f"Image Shape : {images.shape}")
        print(f"target Shape : {targets.shape}")

    # 전체 데이터 개수 확인
    print(f"Dataset 개수 : {len(dataset)}")

    # 첫 번째 데이터 가져오기 (언패킹 = 튜플 안에 들어 있는 값을 각각의 변수에 나눠서 저장)
    image_tensor, target_tensor = dataset[3]

    print(f"이미지 Tensor 형태 : {image_tensor.shape}")
    print(f"정답 Tensor 형태 : {target_tensor.shape}")
    print(f"정답 Tensor 값 : {target_tensor}")




    
