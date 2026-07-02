"""
DuckDB 기반 조인 — data/channel, data/appsflyer 폴더의 모든 CSV를 glob으로 읽어
날짜/채널/캠페인/그룹/소재 기준으로 조인하고 채널별 ROAS를 계산해 저장한다.

pandas 대비: 폴더 전체를 SQL로 직접 스캔하므로 파일이 수백~수천 개로 늘어도
메모리에 다 올리지 않고 처리한다. 컬럼/타입은 read_csv가 자동 추론한다.

실행:  python dashboard/join_duckdb.py
"""
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parent.parent
CHANNEL_GLOB = (ROOT / "data" / "channel" / "*.csv").as_posix()
APPSFLYER_GLOB = (ROOT / "data" / "appsflyer" / "*.csv").as_posix()
OUT_DIR = ROOT / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()  # in-memory

# 앱스플라이어 미디어소스 → 채널명 매핑은 CASE 로 처리
con.execute(f"""
CREATE OR REPLACE VIEW channel AS
    SELECT * FROM read_csv_auto('{CHANNEL_GLOB}', header=true, union_by_name=true);

CREATE OR REPLACE VIEW appsflyer AS
    SELECT
        *,
        CASE 미디어소스
            WHEN 'googleadwords_int' THEN '구글'
            WHEN 'Facebook Ads'      THEN '메타'
            WHEN 'naver_search'      THEN '네이버'
            ELSE 미디어소스
        END AS 채널
    FROM read_csv_auto('{APPSFLYER_GLOB}', header=true, union_by_name=true);
""")

# 1) 로우 레벨 조인 (일/채널/캠페인/그룹/소재)
con.execute("""
CREATE OR REPLACE TABLE joined AS
SELECT
    c.*,
    a.클릭      AS 클릭_af,
    a.회원가입  AS 회원가입_af,
    a.구매      AS 구매_af,
    a.구매매출  AS 구매매출_af
FROM channel c
LEFT JOIN appsflyer a
    ON c.일       = a.일
   AND c.채널     = a.채널
   AND c.캠페인   = a.캠페인
   AND c.그룹     = a.그룹
   AND c.소재     = a.소재;
""")

# 2) 채널별 ROAS 집계
con.execute("""
CREATE OR REPLACE TABLE channel_roas AS
SELECT
    채널,
    SUM(노출)                                    AS 노출,
    SUM(클릭)                                    AS 클릭,
    SUM(비용)                                    AS 비용,
    SUM(구매)                                    AS 구매_매체,
    SUM(구매매출)                                AS 구매매출_매체,
    SUM(구매_af)                                 AS 구매_af,
    SUM(구매매출_af)                             AS 구매매출_af,
    ROUND(SUM(구매매출)    * 100.0 / SUM(비용))   AS "ROAS_매체(%)",
    ROUND(SUM(구매매출_af) * 100.0 / SUM(비용))   AS "ROAS_AF(%)"
FROM joined
GROUP BY 채널
ORDER BY "ROAS_매체(%)" DESC;
""")

# 3) 파일 저장
#    - 내부용: Parquet (타입 보존, 압축, 대용량 빠름)
#    - 공유용: CSV UTF-8 BOM (엑셀에서 한글 안 깨짐)
def save_both(table: str, stem: str):
    csv_path = (OUT_DIR / f"{stem}.csv").as_posix()
    pq_path = (OUT_DIR / f"{stem}.parquet").as_posix()
    con.execute(f"COPY {table} TO '{pq_path}' (FORMAT PARQUET);")          # 내부용
    con.execute(f"COPY {table} TO '{csv_path}' (HEADER, DELIMITER ',');")  # 공유용
    raw = Path(csv_path).read_bytes()                                      # BOM 추가
    if not raw.startswith(b"\xef\xbb\xbf"):
        Path(csv_path).write_bytes(b"\xef\xbb\xbf" + raw)
    return csv_path, pq_path

joined_files = save_both("joined", "joined_duckdb")
roas_files = save_both("channel_roas", "channel_roas_duckdb")

n = con.execute("SELECT COUNT(*) FROM joined").fetchone()[0]
print(f"joined rows: {n}\n")
print("[내부용 Parquet]")
print(" ", joined_files[1])
print(" ", roas_files[1])
print("[공유용 CSV (UTF-8 BOM)]")
print(" ", joined_files[0])
print(" ", roas_files[0])
print()
print(con.execute("SELECT * FROM channel_roas").fetchdf().to_string(index=False))
