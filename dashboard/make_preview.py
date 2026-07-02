"""대시보드 핵심 차트를 정적 PNG로 렌더링 (결과 미리보기용)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 한글 폰트 (Windows 맑은 고딕)
for fp in [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\malgunbd.ttf"]:
    try:
        font_manager.fontManager.addfont(fp)
    except Exception:
        pass
plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

from data_loader import build_joined

df = build_joined()
fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle("마케팅 성과 대시보드 미리보기 (2025-01-01)", fontsize=16, fontweight="bold")

# 1) 채널별 비용 vs 구매매출
by_ch = df.groupby("채널")[["비용", "구매매출"]].sum()
by_ch.plot(kind="bar", ax=axes[0, 0], color=["#888", "#2b7"])
axes[0, 0].set_title("채널별 비용 vs 구매매출")
axes[0, 0].tick_params(axis="x", rotation=0)

# 2) 채널별 ROAS
roas = (by_ch["구매매출"] / by_ch["비용"] * 100).round(0)
roas.plot(kind="bar", ax=axes[0, 1], color="#4a90d9")
axes[0, 1].set_title("채널별 ROAS(%)")
axes[0, 1].tick_params(axis="x", rotation=0)
for i, v in enumerate(roas):
    axes[0, 1].text(i, v, f"{v:,.0f}%", ha="center", va="bottom")

# 3) 캠페인별 구매매출
by_cmp = df.groupby("캠페인")["구매매출"].sum().sort_values()
by_cmp.plot(kind="barh", ax=axes[1, 0], color="#7b6")
axes[1, 0].set_title("캠페인별 구매매출")

# 4) 소재 TOP8 구매매출
by_cr = df.groupby("소재")["구매매출"].sum().sort_values().tail(8)
by_cr.plot(kind="barh", ax=axes[1, 1], color="#d98a4a")
axes[1, 1].set_title("소재 TOP8 (구매매출)")

plt.tight_layout()
out = "dashboard/preview.png"
plt.savefig(out, dpi=110, bbox_inches="tight")
print("saved", out)
