import pandas as pd
import requests
import re
import time
from pathlib import Path
# =====================================================
# [사용자 설정 영역]
# =====================================================
KAKAO_REST_API_KEY = "f0291e3edfb99204ad274e5fe07bb1d8"

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "split" / "split_1.xlsx"
OUTPUT_FILE = BASE_DIR / "split_processed" / "split_processed_1.xlsx"

SLEEP_SEC = 0.1
# =====================================================

HEADERS = {"Authorization": f"KakaoAK {KAKAO_REST_API_KEY}"}

# =====================================================
# 전처리: 출구 제거
# =====================================================
def preprocess_place_name(name):
    if pd.isna(name):
        return None
    return re.sub(r'\s*\d+번\s*출구', '', str(name)).strip()

# =====================================================
# 키워드 → 좌표
# =====================================================
def kakao_keyword_to_xy(query):
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    params = {"query": query, "size": 1}

    r = requests.get(url, headers=HEADERS, params=params, timeout=10)
    data = r.json()

    if not data.get("documents"):
        return None, None

    doc = data["documents"][0]
    return doc.get("x"), doc.get("y")

# =====================================================
# 좌표 → 시도 / 시군구 / 행정동
# =====================================================
def kakao_xy_to_admin(x, y):
    url = "https://dapi.kakao.com/v2/local/geo/coord2regioncode.json"
    params = {"x": x, "y": y}

    r = requests.get(url, headers=HEADERS, params=params, timeout=10)
    data = r.json()

    if not data.get("documents"):
        return None, None, None

    for d in data["documents"]:
        if d.get("region_type") == "H":
            return (
                d.get("region_1depth_name"),
                d.get("region_2depth_name"),
                d.get("region_3depth_name"),
            )

    for d in data["documents"]:
        if d.get("region_type") == "B":
            return (
                d.get("region_1depth_name"),
                d.get("region_2depth_name"),
                d.get("region_3depth_name"),
            )

    return None, None, None

# =====================================================
# 좌표 → 전체 주소 (신규)
# =====================================================
def kakao_xy_to_full_address(x, y):
    url = "https://dapi.kakao.com/v2/local/geo/coord2address.json"
    params = {"x": x, "y": y}

    r = requests.get(url, headers=HEADERS, params=params, timeout=10)
    data = r.json()

    if not data.get("documents"):
        return None

    doc = data["documents"][0]

    if doc.get("road_address"):
        return doc["road_address"].get("address_name")

    if doc.get("address"):
        return doc["address"].get("address_name")

    return None

# =====================================================
# 메인 실행
# =====================================================
df = pd.read_excel(INPUT_FILE)

df["시도"] = None
df["시군구"] = None
df["행정동"] = None
df["전체주소"] = None

total = len(df)
print(f"총 {total}건 처리 시작\n")

for i, (idx, row) in enumerate(df.iterrows(), start=1):
    place_raw = row.get("주요상권명")
    place = preprocess_place_name(place_raw)

    if not place:
        print(f"[{i}/{total}] 검색어 없음 → 스킵\n")
        continue

    print(f"[{i}/{total}] 검색어: {place}")

    # -----------------------------
    # 1차 검색
    # -----------------------------
    x, y = kakao_keyword_to_xy(place)

    # -----------------------------
    # 2차: '정류장' 제거
    # -----------------------------
    if (x is None or y is None) and "정류장" in place:
        p2 = place.replace("정류장", "").strip()
        print(f"→ fallback1(정류장 제거): {p2}")
        x, y = kakao_keyword_to_xy(p2)

    # -----------------------------
    # 3차: '건너' 제거
    # -----------------------------
    if (x is None or y is None) and "건너" in place:
        p3 = re.sub(r'\s*건너.*$', '', place).strip()
        print(f"→ fallback2(건너 제거): {p3}")
        x, y = kakao_keyword_to_xy(p3)

    if x and y:
        sido, sigungu, dong = kakao_xy_to_admin(x, y)
        full_addr = kakao_xy_to_full_address(x, y)

        df.at[idx, "시도"] = sido
        df.at[idx, "시군구"] = sigungu
        df.at[idx, "행정동"] = dong
        df.at[idx, "전체주소"] = full_addr

        print(f"→ {sido}, {sigungu}, {dong}")
        print(f"→ 전체주소: {full_addr}\n")
    else:
        print("→ 검색 실패 (좌표 없음)\n")

    time.sleep(SLEEP_SEC)

# =====================================================
# 저장
# =====================================================
df.to_excel(OUTPUT_FILE, index=False)

print("처리 완료")
print(f"결과 파일 저장 위치:\n{OUTPUT_FILE}")