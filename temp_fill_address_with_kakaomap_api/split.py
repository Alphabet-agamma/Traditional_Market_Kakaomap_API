import pandas as pd
from pathlib import Path

# ===============================
# 사용자 설정
# ===============================
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "1.카드데이터_주요상권기준.xlsx"
OUTPUT_DIR = BASE_DIR / "split"

ROWS_PER_FILE = 18_000

# ===============================
# 출력 폴더 생성
# ===============================
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ===============================
# 엑셀 읽기
# ===============================
df = pd.read_excel(INPUT_FILE)

total_rows = len(df)
num_files = (total_rows + ROWS_PER_FILE - 1) // ROWS_PER_FILE  # 더 깔끔한 계산

# ===============================
# 분할 저장
# ===============================
for i in range(num_files):
    start_row = i * ROWS_PER_FILE
    end_row = min(start_row + ROWS_PER_FILE, total_rows)

    chunk = df.iloc[start_row:end_row]

    output_path = OUTPUT_DIR / f"split_{i + 1}.xlsx"
    chunk.to_excel(output_path, index=False)

    print(f"저장 완료: {output_path.name} ({len(chunk)}행)")

print("모든 파일 분할 완료")
