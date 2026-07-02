"""공개 데모용 더미 데이터 생성 — 실제 스키마/네이밍 규칙을 그대로 따르되 숫자는 가짜.
sample_data/channel, sample_data/appsflyer 에 14일치 CSV를 쓴다."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
ROOT = Path(__file__).resolve().parent.parent
CH_DIR = ROOT / "sample_data" / "channel"
AF_DIR = ROOT / "sample_data" / "appsflyer"
CH_DIR.mkdir(parents=True, exist_ok=True)
AF_DIR.mkdir(parents=True, exist_ok=True)

CH_HEADER = ["일", "채널", "채널분류", "캠페인", "캠페인목적", "그룹", "소재",
             "노출", "클릭", "비용", "회원가입", "구매", "구매매출"]
AF_HEADER = ["일", "미디어소스", "캠페인", "그룹", "소재", "클릭", "회원가입", "구매", "구매매출"]

MS = {"구글": ("googleadwords_int", "외부"), "메타": ("Facebook Ads", "외부"),
      "네이버": ("naver_search", "자체")}
# (채널, 캠페인, 목적, [그룹], [소재])
ROWS = [
    ("구글", "GGL_CMP_01_플러스가입", "플러스가입", ["논타겟", "유사타겟"],
     ["VID_플러스멤버십_겨울_A_v1", "IMG_플러스멤버십_겨울_B_v1", "CRS_플러스멤버십_겨울_v1", "IMG_적립혜택_겨울_v2"]),
    ("구글", "GGL_CMP_02_리타겟팅", "리타겟팅", ["리마케팅"],
     ["VID_할인쿠폰_겨울_A_v1", "IMG_할인쿠폰_겨울_B_v1", "CRS_특가_겨울_v1"]),
    ("구글", "GGL_CMP_03_첫구매", "첫구매", ["논타겟", "유사타겟"],
     ["VID_적립혜택_겨울_A_v1", "IMG_적립혜택_겨울_B_v1", "CRS_할인쿠폰_겨울_v1"]),
    ("메타", "META_CMP_01_신규유저", "신규유저", ["논타겟"],
     ["VID_플러스멤버십_겨울_A_v1", "IMG_적립혜택_겨울_B_v1", "CRS_플러스멤버십_겨울_v1"]),
    ("메타", "META_CMP_02_룩얼라이크", "룩얼라이크", ["유사타겟"],
     ["VID_플러스멤버십_겨울_A_v1", "IMG_할인쿠폰_겨울_B_v1", "CRS_특가_겨울_v1"]),
    ("메타", "META_CMP_03_재구매", "재구매", ["VIP", "윈백"],
     ["IMG_배송혜택_겨울_A_v1", "VID_적립혜택_겨울_B_v1", "CRS_신상품_겨울_v1"]),
    ("네이버", "NVR_CMP_01_브랜드KW", "브랜드KW", ["논타겟"], ["TXT_플러스멤버십_겨울_A_v1"]),
    ("네이버", "NVR_CMP_02_일반KW", "일반KW", ["논타겟"],
     ["TXT_할인쿠폰_겨울_A_v1", "TXT_플러스멤버십_겨울_B_v1"]),
    ("네이버", "NVR_CMP_03_재구매", "재구매", ["VIP", "윈백"],
     ["IMG_배송혜택_겨울_A_v1", "VID_적립혜택_겨울_B_v1", "CRS_신상품_겨울_v1"]),
]

start = date(2025, 1, 1)
for d in range(14):
    day = (start + timedelta(days=d)).isoformat()
    ch_rows, af_rows = [], []
    for ch, cmp_, purpose, groups, creatives in ROWS:
        ms, cls = MS[ch]
        for grp in groups:
            for cr in creatives:
                clicks = random.randint(200, 2600)
                imp = clicks * random.randint(30, 70)
                cost = clicks * random.randint(120, 260)
                signup = int(clicks * random.uniform(0.05, 0.13))
                buy = int(clicks * random.uniform(0.02, 0.06))
                rev = buy * random.randint(45000, 130000)
                ch_rows.append([day, ch, cls, cmp_, purpose, grp, cr,
                                imp, clicks, cost, signup, buy, rev])
                # appsflyer: 어트리뷰션이라 대체로 10~15% 낮게
                af_rows.append([day, ms, cmp_, grp, cr,
                                int(clicks * 0.97), int(signup * 0.85),
                                int(buy * 0.82), int(rev * 0.86)])

    with open(CH_DIR / f"{day}_channel.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp); w.writerow(CH_HEADER); w.writerows(ch_rows)
    with open(AF_DIR / f"{day}_appsflyer.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp); w.writerow(AF_HEADER); w.writerows(af_rows)

print(f"generated 14 days into {CH_DIR} and {AF_DIR}")
