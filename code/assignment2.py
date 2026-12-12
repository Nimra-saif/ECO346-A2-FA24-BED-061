# ECO346 Assignment 2 | FA24-BED-061
# Run from the repository root:  python code/assignment2.py
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform
from statsmodels.tsa.filters.hp_filter import hpfilter

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = Path("figures"); FIG.mkdir(exist_ok=True)

FOCUS = "USA"
MINE = ["USA", "FRA", "CHN", "ECU", "HND", "PAK"]
NAME = {"USA": "United States", "FRA": "France", "CHN": "China",
        "ECU": "Ecuador", "HND": "Honduras", "PAK": "Pakistan"}
COL = {"USA": "#0072B2", "FRA": "#CC79A7", "CHN": "#D55E00",
       "ECU": "#E69F00", "HND": "#56B4E9", "PAK": "#009E73"}
BASE_YEAR = 2000   # Question 3 index base year

plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "svg.fonttype": "none"})

def save(fig, name):
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)

def spread(values, gap):
    """Move label positions apart so that they do not overlap."""
    order = np.argsort(values)
    out = np.array(values, dtype=float)
    for a, b in zip(order[:-1], order[1:]):
        out[b] = max(out[b], out[a] + gap)
    return out

# ---------- Cross-section (Q1-Q2) ----------
IND = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross", "internet",
       "lfp_female", "fertility", "urban"]
wdi = pd.read_csv(BASE + "wdi_multi.csv")
countries = pd.read_csv(BASE + "countries.csv")
w = wdi[wdi.year.between(2019, 2024) & wdi.iso3.isin(countries.iso3)].sort_values("year")
cs = w.groupby("iso3")[IND].last().dropna()     # latest non-missing value per indicator
print("Countries in cross-section:", len(cs))
assert len(cs) == 137

# ---------- Question 1 ----------
def score(x, lo, hi):
    return ((x - lo) / (hi - lo)).clip(0, 1)

s = pd.DataFrame(index=cs.index)
s["GDP (log)"] = score(np.log(cs.gdppc_ppp), np.log(100), np.log(75000))
s["Life exp."] = score(cs.life_exp, 20, 85)
s["Child survival"] = score(cs.u5mr, 200, 0)
s["Tertiary"] = score(cs.ter_gross, 0, 100)
s["Internet"] = score(cs.internet, 0, 100)
s["Women's LFP"] = score(cs.lfp_female, 0, 100)
five = s.columns[:5]

idx = pd.DataFrame({"I1": s[five].mean(axis=1),
                    "I2": s[five].prod(axis=1) ** (1 / 5),
                    "I3": s.mean(axis=1)})
rank = idx.rank(ascending=False, method="min").astype(int)
print("\nWorld ranks (of 137):\n", rank.loc[MINE])
mine = rank.loc[MINE]
print("Mean |I1-I2|:", round((mine.I1 - mine.I2).abs().mean(), 2),
      " Mean |I1-I3|:", round((mine.I1 - mine.I3).abs().mean(), 2))
print("\nScores:\n", s.loc[MINE].round(2))

fig, ax = plt.subplots(figsize=(9, 7))
x = [0, 1, 2]
cols = ["I2", "I1", "I3"]                        # I1 in the middle: both changes start from it
left = spread(mine["I2"].values, 5)
right = spread(mine["I3"].values, 5)
for i, c in enumerate(MINE):
    y = mine.loc[c, cols].values
    ax.plot(x, y, "-o", color=COL[c], lw=2)
    ax.text(-0.07, left[i], f"{NAME[c]}  {y[0]}", ha="right", va="center", color=COL[c])
    ax.text(2.07, right[i], f"{y[2]}  {NAME[c]}", ha="left", va="center", color=COL[c])
    ax.annotate(str(y[1]), (1, y[1]), xytext=(0, 6), textcoords="offset points",
                ha="center", color=COL[c], fontsize=9)
ax.set_xticks(x, ["I2\ngeometric, 5 indicators", "I1\narithmetic, 5 indicators",
                  "I3\narithmetic, 6 indicators"])
ax.set_xlim(-0.7, 2.7); ax.invert_yaxis()
ax.set_ylabel("World rank (1 = highest, of 137)")
ax.set_title("Figure 1. World ranks of six countries under three indices", loc="left")
save(fig, "fig1_slopegraph.svg")

# ---------- Question 2 ----------
d = cs.copy(); d["gdppc_ppp"] = np.log(d.gdppc_ppp)
corr = d.corr(method="spearman")
avg_abs = (corr.abs().sum() - 1) / 7
print("\nMean |Spearman rho| with the other seven:\n", avg_abs.sort_values().round(3))
dist = 1 - corr.values                            # signed distance: moving together = close
np.fill_diagonal(dist, 0)
order = leaves_list(linkage(squareform(dist, checks=False), method="average",
                            optimal_ordering=True))
corr = corr.iloc[order, order]
print("\nCorrelations:\n", corr.round(2).to_string())
LAB = {"gdppc_ppp": "GDP per capita (log)", "life_exp": "Life expectancy",
       "u5mr": "Under-5 mortality", "ter_gross": "Tertiary enrollment",
       "internet": "Internet use", "lfp_female": "Women's LFP",
       "fertility": "Fertility", "urban": "Urban share"}
fig, ax = plt.subplots(figsize=(8, 6.8))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
labels = [LAB[c] for c in corr.columns]
ax.set_xticks(range(8), labels, rotation=45, ha="right"); ax.set_yticks(range(8), labels)
for i in range(8):
    for j in range(8):
        v = corr.iat[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8,
                color="white" if abs(v) > 0.6 else "black")
fig.colorbar(im, ax=ax, label="Spearman rank correlation", shrink=0.8)
ax.set_title("Figure 2a. Rank correlations, 137 countries", loc="left")
save(fig, "fig2a_heatmap.svg")

fig, axes = plt.subplots(2, 3, figsize=(11, 6.5), sharex=True)
world_med = s.median()
for ax, c in zip(axes.flat, MINE):
    y = np.arange(6)
    ax.barh(y, s.loc[c], color=COL[c])
    ax.plot(world_med, y, "k|", ms=14, mew=2)
    for k, v in enumerate(s.loc[c]):
        ax.text(v + 0.02, k, f"{v:.2f}", va="center", fontsize=8)
    ax.set_yticks(y, s.columns if ax in axes[:, 0] else [""] * 6)
    ax.set_ylim(5.6, -0.6); ax.set_xlim(0, 1.18)
    ax.set_title(NAME[c], color=COL[c])
fig.suptitle("Figure 2b. Goalpost scores (0-1). Black tick = median of 137 countries")
fig.tight_layout()
save(fig, "fig2b_profiles.svg")

# ---------- Panel (Q3-Q4) ----------
mpd = pd.read_csv(BASE + "mpd2023.csv")
m = mpd[mpd.year.between(1950, 2022) & ~mpd.countrycode.isin(["RUS", "SUN", "CSK", "YUG"])]
panel = m.pivot(index="year", columns="countrycode", values="gdppc").dropna(axis=1)
print("\nCountries in panel:", panel.shape[1])
assert panel.shape == (73, 141)

# ---------- Question 3 ----------
y = panel[FOCUS]
ln = np.log(y)
ma = ln.rolling(5, center=True).mean()
cycle, hp = hpfilter(ln, lamb=100)
growth = 100 * (ln[2022] - ln[1950]) / 72
print(f"Average annual growth 1950-2022: {growth:.2f}%")
print("\nLast years:\n", pd.DataFrame({"ln": ln, "MA5": ma, "HP": hp}).loc[2016:2022].round(4))

fig, ax = plt.subplots(2, 2, figsize=(12, 8))
ax[0, 0].plot(y, color=COL[FOCUS]); ax[0, 0].set_title("(a) Level, linear axis", loc="left")
ax[0, 1].plot(y, color=COL[FOCUS]); ax[0, 1].set_yscale("log")
ax[0, 1].set_title("(b) Level, log axis", loc="left")
ax[0, 1].set_yticks([15000, 20000, 30000, 40000, 60000],
                    ["15,000", "20,000", "30,000", "40,000", "60,000"])
ax[0, 1].minorticks_off()
for a in ax[0]:
    a.set_ylabel("GDP per capita (2011 int. $)")
ax[1, 0].plot(100 * y / y[BASE_YEAR], color=COL[FOCUS])
ax[1, 0].axhline(100, color="grey", lw=0.8, ls="--"); ax[1, 0].axvline(BASE_YEAR, color="grey", lw=0.8, ls="--")
ax[1, 0].set_title(f"(c) Index, {BASE_YEAR} = 100", loc="left"); ax[1, 0].set_ylabel("Index")
ax[1, 1].plot(ln, color="#999999", lw=1, label="log GDP per capita")
ax[1, 1].plot(ma, color="#D55E00", label="5-year centred moving average")
ax[1, 1].plot(hp, color="black", ls="--", label="HP trend (lambda = 100)")
ax[1, 1].set_title("(d) Log level, moving average and HP trend", loc="left")
ax[1, 1].set_ylabel("ln GDP per capita"); ax[1, 1].legend(frameon=False, fontsize=8)
fig.suptitle("Figure 3. United States, GDP per capita, 1950-2022")
fig.tight_layout()
save(fig, "fig3_four_views.svg")

# ---------- Question 4 ----------
fig, ax = plt.subplots(figsize=(10, 6.5))
ax.plot(panel, color="#cccccc", lw=0.5)
ends = spread(np.log10(panel.loc[2022, MINE]).values, 0.085)
for i, c in enumerate(MINE):
    ax.plot(panel[c], color=COL[c], lw=2.2)
    ax.text(2023, 10 ** ends[i], NAME[c], color=COL[c], va="center")
ax.set_yscale("log"); ax.set_xlim(1950, 2036)
ax.set_ylabel("GDP per capita (2011 int. $, log scale)")
ax.set_title("Figure 4a. 141 countries (grey) and six highlighted, 1950-2022", loc="left")
save(fig, "fig4a_spaghetti.svg")

fig, ax = plt.subplots(figsize=(10, 6))
print()
ev = {}
for c in MINE:
    hit = panel.index[panel[c] >= 2 * panel.loc[1950, c]]
    if len(hit) == 0:
        print(c, "never doubled"); continue
    t0 = hit[0]; print(c, "doubling year:", t0)
    seg = panel.loc[max(1950, t0 - 10):min(2022, t0 + 25), c]
    ev[c] = (seg.index - t0, 100 * seg / panel.loc[t0, c], t0)
ends = spread([v[1].iloc[-1] for v in ev.values()], 9)
for i, (c, (t, v, t0)) in enumerate(ev.items()):
    ax.plot(t, v, color=COL[c], lw=2)
    ax.text(26, ends[i], f"{NAME[c]} (t=0: {t0})", color=COL[c], va="center")
ax.axvline(0, color="grey", lw=0.8, ls="--"); ax.axhline(100, color="grey", lw=0.8, ls="--")
ax.set_xlim(-10, 40); ax.set_xticks(range(-10, 26, 5))
ax.set_xlabel("Years from doubling year"); ax.set_ylabel("GDP per capita (t = 0 is 100)")
ax.set_title("Figure 4b. Growth in event time", loc="left")
save(fig, "fig4b_event_time.svg")

sd6 = np.log(panel[MINE]).std(axis=1, ddof=1)     # sample standard deviation
sdw = np.log(panel).std(axis=1, ddof=1)
print("\nSD six :", {k: round(float(sd6[k]), 4) for k in [1950, 2022]})
print("SD 141 :", {k: round(float(sdw[k]), 4) for k in [1950, 2022]})
print("SD six, population formula:", np.log(panel[MINE]).std(axis=1, ddof=0).loc[[1950, 2022]].round(4).tolist())
print("SD six min/max:", sd6.idxmin(), round(sd6.min(), 2), sd6.idxmax(), round(sd6.max(), 2))
fig, ax = plt.subplots(figsize=(10, 5.5))
for series, color, lab in [(sd6, "#D55E00", "Six countries"), (sdw, "#555555", "All 141 countries")]:
    ax.plot(series, color=color, lw=2)
    ax.text(2023, series[2022], lab, color=color, va="center")
ax.set_xlim(1950, 2038); ax.set_ylim(0)
ax.set_ylabel("Standard deviation of log GDP per capita")
ax.set_title("Figure 4c. Sigma convergence, 1950-2022", loc="left")
save(fig, "fig4c_sigma.svg")
