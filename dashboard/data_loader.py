"""
공용 데이터 로더 — data/channel, data/appsflyer 폴더의 모든 일별 CSV를
전부 읽어 합치고(concat), 채널명을 매핑해 조인하고, 파생지표를 계산한다.

새 날짜 파일을 각 폴더에 넣기만 하면 glob이 자동으로 잡아 반영한다.
"""
from pathlib import Path
import pandas as pd

# 프로젝트 루트 기준 데이터 폴더
# 실데이터(data/)가 있으면 그걸 쓰고, 없으면(공개 배포 환경 등) 더미(sample_data/)로 폴백
ROOT = Path(__file__).resolve().parent.parent


def _pick(sub: str) -> Path:
    real = ROOT / "data" / sub
    if real.exists() and any(real.glob("*.csv")):
        return real
    return ROOT / "sample_data" / sub


CHANNEL_DIR = _pick("channel")
APPSFLYER_DIR = _pick("appsflyer")

# 조인 키 (날짜+채널+캠페인+그룹+소재)
JOIN_KEYS = ["일", "채널", "캠페인", "그룹", "소재"]

# appsflyer 미디어소스 → channel 채널명 매핑
MEDIA_SOURCE_TO_CHANNEL = {
    "googleadwords_int": "구글",
    "Facebook Ads": "메타",
    "naver_search": "네이버",
}


def _read_all_csvs(folder: Path) -> pd.DataFrame:
    files = sorted(folder.glob("*.csv"))
    if not files:
        return pd.DataFrame()
    frames = [pd.read_csv(f, encoding="utf-8") for f in files]
    return pd.concat(frames, ignore_index=True)


def load_channel() -> pd.DataFrame:
    df = _read_all_csvs(CHANNEL_DIR)
    if df.empty:
        return df
    df["일"] = pd.to_datetime(df["일"]).dt.date
    return df


def load_appsflyer() -> pd.DataFrame:
    df = _read_all_csvs(APPSFLYER_DIR)
    if df.empty:
        return df
    df["일"] = pd.to_datetime(df["일"]).dt.date
    # 미디어소스를 channel 채널명으로 변환해 조인 가능하게
    df["채널"] = df["미디어소스"].map(MEDIA_SOURCE_TO_CHANNEL).fillna(df["미디어소스"])
    return df


SEASONS = {"봄", "여름", "가을", "겨울"}
CREATIVE_TYPES = {"VID", "IMG", "CRS", "TXT"}


def parse_creative(name: str) -> dict:
    """소재명 5속성 파싱: [타입]_[테마]_[시즌]_[AB]_[버전]
    예) VID_플러스멤버십_겨울_A_v1 → 타입=VID, 테마=플러스멤버십, 시즌=겨울, AB=A, 버전=v1
    AB가 없는 경우(CRS_플러스멤버십_겨울_v1)도 안전 처리."""
    out = {"타입": None, "테마": None, "시즌": None, "AB": None, "버전": None}
    if not isinstance(name, str):
        return out
    toks = name.split("_")
    if toks and toks[0] in CREATIVE_TYPES:
        out["타입"] = toks[0]
        toks = toks[1:]
    if toks and toks[-1].lower().startswith("v") and toks[-1][1:].isdigit():
        out["버전"] = toks[-1]
        toks = toks[:-1]
    if toks and toks[-1] in {"A", "B"}:
        out["AB"] = toks[-1]
        toks = toks[:-1]
    if toks and toks[-1] in SEASONS:
        out["시즌"] = toks[-1]
        toks = toks[:-1]
    if toks:
        out["테마"] = "_".join(toks)
    return out


def build_joined() -> pd.DataFrame:
    """channel(매체 집계) 기준 + appsflyer(어트리뷰션) 지표를 접미사로 병합."""
    ch = load_channel()
    af = load_appsflyer()
    if ch.empty:
        return ch

    if not af.empty:
        af_slim = af[JOIN_KEYS + ["클릭", "회원가입", "구매", "구매매출"]].copy()
        af_slim = af_slim.rename(columns={
            "클릭": "클릭_af", "회원가입": "회원가입_af",
            "구매": "구매_af", "구매매출": "구매매출_af",
        })
        merged = ch.merge(af_slim, on=JOIN_KEYS, how="left")
    else:
        merged = ch

    # 파생지표 (channel 매체 지표 기준)
    merged["CTR(%)"] = (merged["클릭"] / merged["노출"] * 100).round(2)
    merged["CPC"] = (merged["비용"] / merged["클릭"]).round(0)
    merged["CPA"] = (merged["비용"] / merged["구매"].replace(0, pd.NA)).round(0)
    merged["ROAS(%)"] = (merged["구매매출"] / merged["비용"] * 100).round(0)

    # 소재 5속성 파싱 컬럼 추가
    attrs = merged["소재"].apply(parse_creative).apply(pd.Series)
    attrs.columns = ["소재타입", "소재테마", "소재시즌", "소재AB", "소재버전"]
    merged = pd.concat([merged, attrs], axis=1)
    return merged


if __name__ == "__main__":
    df = build_joined()
    print("rows:", len(df))
    print("columns:", list(df.columns))
    print(df.head())
