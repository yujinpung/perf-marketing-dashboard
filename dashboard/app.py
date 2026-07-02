"""
퍼포먼스 마케팅 대시보드 (Streamlit) — 6탭 구성

실행:  streamlit run dashboard/app.py
data/channel, data/appsflyer 폴더에 일별 CSV를 넣으면 자동 반영된다.
탭: 전체추세 · 목적별 · 소재속성 · A/B테스트 · 타겟그룹 · 캠페인랭킹
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from data_loader import build_joined

st.set_page_config(page_title="퍼마 성과 대시보드", page_icon="📊", layout="wide")

# ─── 팔레트 & 스타일 ───
ACCENT, ACCENT2 = "#6C5CE7", "#00B8A9"
INK = "#1A1A2E"
SEQ = ["#6C5CE7", "#00B8A9", "#F6A609", "#FF6B6B", "#4A90D9", "#9B59B6"]
px.defaults.color_discrete_sequence = SEQ
px.defaults.template = "plotly_white"

st.markdown("""
<style>
  @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');
  html, body, [class*="css"] { font-family:'Pretendard',-apple-system,sans-serif; }
  #MainMenu, footer, header {visibility:hidden;}
  .block-container { padding-top:2rem; max-width:1320px; }
  .hero { background:linear-gradient(120deg,#6C5CE7,#8E7BFF 55%,#00B8A9 140%);
          border-radius:20px; padding:22px 30px; margin-bottom:16px; color:#fff;
          box-shadow:0 12px 30px rgba(108,92,231,.25); }
  .hero h1 { font-size:1.55rem; font-weight:800; margin:0; letter-spacing:-.02em; }
  .hero p { margin:5px 0 0; opacity:.9; font-size:.9rem; }
  div[data-testid="stMetric"] { background:#fff; border:1px solid #ECECF4; border-radius:14px;
        padding:14px 18px; box-shadow:0 4px 14px rgba(26,26,46,.05); }
  div[data-testid="stMetricLabel"] p { color:#8A8AA3; font-weight:600; font-size:.8rem; }
  .stTabs [data-baseweb="tab-list"] { gap:4px; }
  .stTabs [data-baseweb="tab"] { font-weight:700; padding:8px 14px; }
</style>
""", unsafe_allow_html=True)


def style_fig(fig, h=360):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=34, b=10),
        font=dict(family="Pretendard", color=INK, size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False), yaxis=dict(gridcolor="#EFEFF6"))
    return fig


def won(x):
    return f"₩{x:,.0f}"


df = build_joined()
if df.empty:
    st.warning("data/channel 폴더에 CSV가 없습니다. 파일을 넣고 새로고침(R)하세요.")
    st.stop()

st.markdown('<div class="hero"><h1>📊 퍼포먼스 마케팅 대시보드</h1>'
            '<p>data 폴더 자동 취합 · 핵심 지표: ROAS & 매출 볼륨</p></div>', unsafe_allow_html=True)

# 사이드바 필터
st.sidebar.header("🎛️ 필터")
dates = sorted(df["일"].unique())
channels = sorted(df["채널"].unique())
sel_dates = st.sidebar.multiselect("날짜", dates, default=dates)
sel_channels = st.sidebar.multiselect("채널", channels, default=channels)
f = df[df["일"].isin(sel_dates) & df["채널"].isin(sel_channels)]
if f.empty:
    st.warning("선택 조건에 데이터가 없습니다.")
    st.stop()


def roas_of(g):
    return (g["구매매출"].sum() / g["비용"].sum() * 100) if g["비용"].sum() else 0


# 공통 KPI 헤더
k1, k2, k3, k4 = st.columns(4)
k1.metric("총 광고비", won(f["비용"].sum()))
k2.metric("총 매출", won(f["구매매출"].sum()))
k3.metric("종합 ROAS", f"{roas_of(f):,.0f}%")
k4.metric("총 구매", f"{f['구매'].sum():,}")

tabs = st.tabs(["📈 전체 추세", "🎯 목적별", "🎨 소재 속성",
                "🅰️🅱️ A/B 테스트", "👥 타겟그룹", "🏆 캠페인 랭킹"])

# ══════════════ ① 전체 추세 ══════════════
with tabs[0]:
    st.markdown("#### 일별 광고비 vs 매출 (이중축) + 채널별 ROAS")
    daily = f.groupby("일", as_index=False).agg(비용=("비용", "sum"), 구매매출=("구매매출", "sum"))
    fig = go.Figure()
    fig.add_bar(x=daily["일"], y=daily["비용"], name="광고비", marker_color="#C9C7E8")
    fig.add_bar(x=daily["일"], y=daily["구매매출"], name="매출", marker_color=ACCENT)
    fig.add_scatter(x=daily["일"], y=(daily["구매매출"] / daily["비용"] * 100),
                    name="ROAS(%)", yaxis="y2", mode="lines+markers",
                    line=dict(color=ACCENT2, width=3))
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="ROAS(%)"),
                      barmode="group")
    st.plotly_chart(style_fig(fig), use_container_width=True)
    if len(daily) == 1:
        st.caption("※ 현재 1일치 데이터라 추세선은 점 하나로 보입니다. 날짜 파일이 쌓이면 자동으로 채워집니다.")

    by_ch = f.groupby("채널", as_index=False).agg(비용=("비용", "sum"), 구매매출=("구매매출", "sum"))
    by_ch["ROAS(%)"] = (by_ch["구매매출"] / by_ch["비용"] * 100).round(0)
    fig2 = px.bar(by_ch.sort_values("ROAS(%)"), x="ROAS(%)", y="채널", orientation="h",
                  color="ROAS(%)", color_continuous_scale=["#D7D2F7", ACCENT], text="ROAS(%)")
    fig2.update_traces(texttemplate="%{text:,.0f}%", textposition="outside")
    fig2.update_layout(coloraxis_showscale=False)
    st.plotly_chart(style_fig(fig2, 300), use_container_width=True)

# ══════════════ ② 목적별 ══════════════
with tabs[1]:
    st.markdown("#### 캠페인 목적별 ROAS + 비용/매출 비중")
    g = f.groupby("캠페인목적", as_index=False).agg(비용=("비용", "sum"), 구매매출=("구매매출", "sum"),
                                              구매=("구매", "sum"))
    g["ROAS(%)"] = (g["구매매출"] / g["비용"] * 100).round(0)
    c1, c2 = st.columns([1.3, 1])
    with c1:
        fig = px.bar(g.sort_values("ROAS(%)"), x="ROAS(%)", y="캠페인목적", orientation="h",
                     color="ROAS(%)", color_continuous_scale=["#CFEFE9", ACCENT2], text="ROAS(%)")
        fig.update_traces(texttemplate="%{text:,.0f}%", textposition="outside")
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_fig(fig), use_container_width=True)
    with c2:
        fig2 = px.pie(g, names="캠페인목적", values="구매매출", hole=.5)
        fig2.update_traces(textinfo="percent+label")
        st.plotly_chart(style_fig(fig2), use_container_width=True)
    st.dataframe(g.sort_values("구매매출", ascending=False), use_container_width=True)

# ══════════════ ③ 소재 속성 (타입별 중심) ══════════════
with tabs[2]:
    st.markdown("#### 소재 속성 분석 — 소재명 5속성 파싱 기반")
    dim = st.radio("분석 기준", ["소재타입", "소재테마", "소재시즌", "소재버전"],
                   horizontal=True, index=0)
    g = f.groupby(dim, as_index=False).agg(비용=("비용", "sum"), 구매매출=("구매매출", "sum"),
                                           클릭=("클릭", "sum"), 노출=("노출", "sum"), 구매=("구매", "sum"))
    g["ROAS(%)"] = (g["구매매출"] / g["비용"] * 100).round(0)
    g["CTR(%)"] = (g["클릭"] / g["노출"] * 100).round(2)
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(g.sort_values("구매매출"), x="구매매출", y=dim, orientation="h",
                     color=dim, text="구매매출")
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
        st.plotly_chart(style_fig(fig), use_container_width=True)
    with c2:
        fig2 = px.bar(g.sort_values("ROAS(%)"), x="ROAS(%)", y=dim, orientation="h",
                      color=dim, text="ROAS(%)")
        fig2.update_traces(texttemplate="%{text:,.0f}%", textposition="outside")
        st.plotly_chart(style_fig(fig2), use_container_width=True)
    st.dataframe(g.sort_values("구매매출", ascending=False), use_container_width=True)

# ══════════════ ④ A/B 테스트 ══════════════
with tabs[3]:
    st.markdown("#### A/B 테스트 — 같은 (채널·목적·시즌·테마) 안에서 A vs B 비교")
    ab = f[f["소재AB"].isin(["A", "B"])].copy()
    if ab.empty:
        st.info("A/B 소재(_A/_B)가 없습니다.")
    else:
        keys = ["채널", "캠페인목적", "소재시즌", "소재테마"]
        piv = ab.groupby(keys + ["소재AB"], as_index=False).agg(
            비용=("비용", "sum"), 구매매출=("구매매출", "sum"))
        piv["ROAS(%)"] = (piv["구매매출"] / piv["비용"] * 100).round(0)
        wide = piv.pivot_table(index=keys, columns="소재AB", values="ROAS(%)").reset_index()
        # A, B 둘 다 있는 세트만 승패 판정
        wide = wide.dropna(subset=[c for c in ["A", "B"] if c in wide.columns])
        if {"A", "B"}.issubset(wide.columns) and not wide.empty:
            wide["승자"] = wide.apply(lambda r: "🅰️ A" if r["A"] > r["B"] else ("🅱️ B" if r["B"] > r["A"] else "="), axis=1)
            wide["세트"] = wide[keys].agg(" · ".join, axis=1)
            m = wide.melt(id_vars=["세트"], value_vars=["A", "B"], var_name="소재", value_name="ROAS(%)")
            fig = px.bar(m, x="세트", y="ROAS(%)", color="소재", barmode="group",
                         color_discrete_map={"A": ACCENT, "B": "#F6A609"})
            st.plotly_chart(style_fig(fig), use_container_width=True)
            st.dataframe(wide[["세트", "A", "B", "승자"]].rename(
                columns={"A": "A ROAS(%)", "B": "B ROAS(%)"}), use_container_width=True)
        else:
            st.info("A와 B가 모두 존재하는 비교 세트가 없습니다. (한쪽만 집행됨)")

# ══════════════ ⑤ 타겟그룹 ══════════════
with tabs[4]:
    st.markdown("#### 타겟그룹별 성과 (논타겟 · 유사타겟 · 리마케팅 · VIP · 윈백)")
    g = f.groupby("그룹", as_index=False).agg(비용=("비용", "sum"), 구매매출=("구매매출", "sum"),
                                            구매=("구매", "sum"), 클릭=("클릭", "sum"))
    g["ROAS(%)"] = (g["구매매출"] / g["비용"] * 100).round(0)
    g["CPA"] = (g["비용"] / g["구매"].replace(0, pd.NA)).round(0)
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(g.sort_values("ROAS(%)"), x="ROAS(%)", y="그룹", orientation="h",
                     color="그룹", text="ROAS(%)")
        fig.update_traces(texttemplate="%{text:,.0f}%", textposition="outside")
        st.plotly_chart(style_fig(fig), use_container_width=True)
    with c2:
        fig2 = px.scatter(g, x="비용", y="구매매출", size="구매", color="그룹",
                          size_max=45, hover_name="그룹")
        st.plotly_chart(style_fig(fig2), use_container_width=True)
    st.dataframe(g.sort_values("구매매출", ascending=False), use_container_width=True)

# ══════════════ ⑥ 캠페인 랭킹 ══════════════
with tabs[5]:
    st.markdown("#### 캠페인 랭킹 — 상태 신호 + ROAS")
    g = f.groupby(["캠페인", "채널"], as_index=False).agg(
        비용=("비용", "sum"), 구매매출=("구매매출", "sum"), 구매=("구매", "sum"))
    g["ROAS(%)"] = (g["구매매출"] / g["비용"] * 100).round(0)
    g = g.sort_values("ROAS(%)", ascending=False)
    hi = g["ROAS(%)"].max()

    # 상태 신호: ROAS 기준 (🟢 우수 / 🟡 보통 / 🔴 저조) — 임계값은 데이터 분포 기반
    def status(r):
        if r >= 1000:
            return "🟢"
        if r >= 500:
            return "🟡"
        return "🔴"
    g["상태"] = g["ROAS(%)"].apply(status)
    g["ROAS바"] = g["ROAS(%)"].apply(lambda v: "█" * int(min(v, hi) / hi * 20))

    st.dataframe(
        g[["상태", "캠페인", "채널", "비용", "구매매출", "ROAS(%)", "ROAS바"]],
        use_container_width=True, hide_index=True,
        column_config={
            "비용": st.column_config.NumberColumn(format="₩%d"),
            "구매매출": st.column_config.NumberColumn(format="₩%d"),
            "ROAS(%)": st.column_config.ProgressColumn(
                "ROAS", format="%d%%", min_value=0, max_value=int(hi)),
        })
    st.caption("🟢 ROAS≥1000% · 🟡 500~1000% · 🔴 <500% (임계값은 목표선 확정 시 교체)")
