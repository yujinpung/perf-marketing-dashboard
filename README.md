# 퍼포먼스 마케팅 대시보드

채널(매체) 데이터 + AppsFlyer(어트리뷰션) 데이터를 일별로 취합·조인해 성과를 시각화하는 Streamlit 대시보드입니다.

## 탭 구성
- 📈 전체 추세 — 일별 광고비 vs 매출(이중축) + 채널별 ROAS
- 🎯 목적별 — 캠페인 목적별 ROAS + 비용/매출 비중
- 🎨 소재 속성 — 소재명 5속성(타입/테마/시즌/AB/버전) 파싱 분석
- 🅰️🅱️ A/B 테스트 — 같은 세트 내 A vs B 승패
- 👥 타겟그룹 — 논타겟/유사/리마/VIP/윈백
- 🏆 캠페인 랭킹 — 🟢🟡🔴 상태 + ROAS 프로그레스바

## 로컬 실행
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

`data/channel/*.csv`, `data/appsflyer/*.csv`가 있으면 그것을, 없으면 `sample_data/`의 더미 데이터를 자동으로 사용합니다.

## 데이터 형식
- 파일명: `YYYY-MM-DD_channel.csv`, `YYYY-MM-DD_appsflyer.csv`
- 조인 키: `일 + 채널 + 캠페인 + 그룹 + 소재`

> ⚠️ 이 공개 저장소의 `sample_data/`는 **가짜 데이터**입니다. 실제 비용·매출 데이터(`data/`)는 `.gitignore`로 제외됩니다.
