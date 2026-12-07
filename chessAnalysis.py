import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

df = pd.read_csv('C:/Andmeteadus/archive/games_cleaned.csv')

print("Winner proportions:")
print(df["winner"].value_counts(normalize=True, dropna=False))

print(f"\nAverage turns: {df['turns'].mean():.2f}")
print(f"Average white rating: {df['white_rating'].mean():.1f}")
print(f"Average black rating: {df['black_rating'].mean():.1f}")

if "duration_valid" in df.columns:
  valid_dur = df.loc[df["duration_valid"], "duration_sec"]
  print(f"Average duration: {valid_dur.mean():.1f} sec")

# Outcomes by game-ending reason
outcome_summary = pd.crosstab(
    df["victory_status"],
    df["winner"],
    margins=True,
    normalize="index"
)
print("Outcome share by victory_status:")
print(outcome_summary.round(3))

# Top openings
min_games = 50
opening_counts = df["opening_name"].value_counts()
popular_openings = opening_counts[opening_counts >= min_games].index

opening_stats = (
    df[df["opening_name"].isin(popular_openings)]
    .groupby("opening_name", observed=False)
    .agg(
        games=("id", "count"),
        white_win_rate=("winner", lambda s: (s == "white").mean()),
        black_win_rate=("winner", lambda s: (s == "black").mean()),
        draw_rate=("winner", lambda s: (s == "draw").mean()),
        avg_turns=("turns", "mean"),
        avg_rating=("white_rating", "mean"),
    )
    .sort_values("games", ascending=False)
)
print(f"\nTop openings (min {min_games} games):")
print(opening_stats.head(10).round(3))

# Time control & rated vs. casual breakdown
if "time_format" in df.columns:
  tc_stats = df.groupby(["time_format", "rated"], observed=False).agg(
      games=("id", "count"),
      avg_turns=("turns", "mean"),
      draw_rate=("winner", lambda s: (s == "draw").mean()),
  )
  print("\nBreakdown by time_format and rated:")
  print(tc_stats.round(3))

# Baseline row
baseline_row = pd.DataFrame({
    "segment": ["Baseline (All Games)"],
    "games": [len(df)],
    "white_win_rate": [(df["winner"] == "white").mean()],
    "black_win_rate": [(df["winner"] == "black").mean()],
    "draw_rate": [(df["winner"] == "draw").mean()],
    "median_turns": [df["turns"].median()],
})

#top openings side by side with the baseline
min_n = 100
vc = df["opening_name"].value_counts()
top_openings = vc[vc >= min_n].head(6).index

method_rows = (
    df[df["opening_name"].isin(top_openings)]
    .groupby("opening_name", observed=False)
    .agg(
        games=("id", "count"),
        white_win_rate=("winner", lambda s: (s == "white").mean()),
        black_win_rate=("winner", lambda s: (s == "black").mean()),
        draw_rate=("winner", lambda s: (s == "draw").mean()),
        median_turns=("turns", "median"),
    )
    .reset_index()
    .rename(columns={"opening_name": "segment"})
    .sort_values("games", ascending=False)
)

comparison_table = pd.concat([baseline_row, method_rows], ignore_index=True)
print(comparison_table.round(3).to_string(index=False))

#----------------------------------------------------------------------------Game outcome on number of moves made
# # Group games into turn brackets
# bins = [0, 20, 40, 60, 80, 100, 120, float("inf")]
# labels = ["1–20", "21–40", "41–60", "61–80", "81–100", "101–120", "121+"]
# turn_bins = pd.cut(df["turns"], bins=bins, labels=labels)

# # Calculate outcome shares within each bracket
# status_order = ["resign", "mate", "outoftime", "draw"]
# existing_statuses = [
#     s for s in status_order if s in df["victory_status"].dropna().unique()
# ]

# outcome_by_turns = (
#     pd.crosstab(turn_bins, df["victory_status"], normalize="index")
#     .reindex(columns=existing_statuses, fill_value=0)
# )

# # Plot 100% stacked bar chart
# fig, ax = plt.subplots(figsize=(9, 4.8))
# colors = ["#4C72B0", "#DD8452", "#55A868", "#8C8C8C"]

# outcome_by_turns.plot(
#     kind="bar",
#     stacked=True,
#     ax=ax,
#     color=colors[: len(existing_statuses)],
#     width=0.75,
# )

# # Add percentage labels inside segments
# for container in ax.containers:
#   bar_labels = [
#       f"{v:.0%}" if v >= 0.06 else "" for v in container.datavalues
#   ]
#   ax.bar_label(
#       container,
#       labels=bar_labels,
#       label_type="center",
#       color="white",
#       fontsize=8.5,
#       fontweight="bold",
#   )

# ax.set_xlabel("Game Length (Turns / Half-Moves)")
# ax.set_ylabel("Proportion of Games")
# ax.set_title("Share of Match Outcomes (Victory Status) by Number of Moves")
# ax.set_ylim(0, 1.0)
# ax.legend(title="Victory Status", bbox_to_anchor=(1.02, 1), loc="upper left")
# plt.xticks(rotation=0)
# plt.tight_layout()
# plt.show()

#----------------------------------------------------------------------------- Win and draw rates across top 15 openings
# vc = df["opening_name"].value_counts()
# top15 = vc[vc >= 100].head(15).index

# opening_rates = (
#     df[df["opening_name"].isin(top15)]
#     .groupby("opening_name", observed=False)["winner"]
#     .value_counts(normalize=True)
#     .unstack(fill_value=0)[["white", "draw", "black"]]
#     .loc[top15]
# )

# ax = opening_rates.plot(
#     kind="barh",
#     stacked=True,
#     figsize=(9, 4.5),
#     color=["#4C72B0", "#8C8C8C", "#DD8452"],
# )
# ax.axvline(
#     (df["winner"] == "white").mean(),
#     color="black",
#     linestyle="--",
#     linewidth=1,
#     label="Base Win Rate",
# )
# ax.set_xlabel("Proportion of Games")
# ax.set_ylabel("Opening Name")
# ax.set_title("Game Outcomes Across the Top 15 Most-Played Openings")
# ax.legend(title="Outcome", bbox_to_anchor=(1.02, 1), loc="upper left")
# plt.tight_layout()
# plt.show()

#-------------------------------------------------------------------------- White win rate by rating difference
# if "rating_diff_white" not in df.columns:
#   df["rating_diff_white"] = df["white_rating"] - df["black_rating"]

# bins = [-2000, -300, -150, -50, 50, 150, 300, 2000]
# labels = [
#     "<-300",
#     "-300 to -150",
#     "-150 to -50",
#     "-50 to +50",
#     "+50 to +150",
#     "+150 to +300",
#     ">+300",
# ]
# rating_bins = pd.cut(df["rating_diff_white"], bins=bins, labels=labels)

# win_by_diff = (
#     df.groupby(rating_bins, observed=False)["winner"]
#     .apply(lambda s: (s == "white").mean())
# )

# fig, ax = plt.subplots(figsize=(8, 4))
# bars = ax.bar(win_by_diff.index.astype(str), win_by_diff.values, color="#4C72B0")
# ax.axhline(
#     (df["winner"] == "white").mean(),
#     color="black",
#     linestyle="--",
#     linewidth=1,
#     label="Baseline White Win Rate",
# )
# ax.bar_label(bars, fmt="{:.0%}", padding=2)
# ax.set_ylim(0, 1.0)
# ax.set_xlabel("White Rating Advantage (White Rating − Black Rating)")
# ax.set_ylabel("White Win Rate")
# ax.set_title("White Win Rate by Rating Difference")
# ax.legend()
# plt.xticks(rotation=25)
# plt.tight_layout()
# plt.show()

# ------------------------------------------------------------------------------- game length by victory status
# fig, ax = plt.subplots(figsize=(7.5, 4))
# statuses = ["mate", "resign", "outoftime", "draw"]
# data_by_status = [
#     df.loc[df["victory_status"] == s, "turns"].dropna() for s in statuses
# ]

# ax.boxplot(data_by_status, tick_labels=statuses, showfliers=False)
# ax.axhline(
#     df["turns"].median(),
#     color="black",
#     linestyle="--",
#     linewidth=1,
#     label="Baseline Median Turns",
# )
# ax.set_xlabel("Victory Status (How the Game Ended)")
# ax.set_ylabel("Game Length (Turns / Half-Moves)")
# ax.set_title("Distribution of Game Length by Victory Status")
# ax.legend()
# plt.tight_layout()
# plt.show()

#---------------------------------------------------------------------------------------turns by time format
# preferred_order = ["bullet", "blitz", "rapid", "classical", "correspondence"]
# available_formats = df["time_format"].dropna().unique().tolist()
# format_order = [f for f in preferred_order if f in available_formats] + [
#     f for f in available_formats if f not in preferred_order
# ]

# data_by_format = [
#     df.loc[df["time_format"] == fmt, "turns"].dropna() for fmt in format_order
# ]

# fig, ax = plt.subplots(figsize=(8, 4.5))
# bp = ax.boxplot(
#     data_by_format,
#     tick_labels=[str(fmt).capitalize() for fmt in format_order],
#     showfliers=False,
#     patch_artist=True,
# )

# colors = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3"]
# for patch, color in zip(bp["boxes"], colors * 2):
#   patch.set_facecolor(color)
#   patch.set_alpha(0.75)

# overall_median = df["turns"].median()
# ax.axhline(
#     overall_median,
#     color="black",
#     linestyle="--",
#     linewidth=1,
#     label=f"Baseline Median ({overall_median:.1f} turns)",
# )

# ax.set_xlabel("Time Format")
# ax.set_ylabel("Game Length (Turns / Half-Moves)")
# ax.set_title("Distribution of Game Length (Turns) by Time Format")
# ax.legend()
# plt.tight_layout()
# plt.show()

#------------------------------------------------------------------------------------------- game length by victory status
# statuses = ["resign", "mate", "outoftime", "draw"]
# existing_statuses = [
#     s for s in statuses if s in df["victory_status"].dropna().unique()
# ]
# decisive_statuses = [s for s in existing_statuses if s != "draw"]

# white_medians = [
#     df.loc[(df["victory_status"] == s) & (df["winner"] == "white"), "turns"].median()
#     for s in decisive_statuses
# ]
# black_medians = [
#     df.loc[(df["victory_status"] == s) & (df["winner"] == "black"), "turns"].median()
#     for s in decisive_statuses
# ]

# x = np.arange(len(decisive_statuses))
# width = 0.35

# fig, ax = plt.subplots(figsize=(9, 4.6))

# bars_w = ax.bar(
#     x - width / 2,
#     white_medians,
#     width,
#     label="White Win",
#     color="#4C72B0",
# )
# bars_b = ax.bar(
#     x + width / 2,
#     black_medians,
#     width,
#     label="Black Win",
#     color="#DD8452",
# )

# if "draw" in existing_statuses:
#   draw_pos = len(decisive_statuses) + 0.4
#   draw_median = df.loc[df["victory_status"] == "draw", "turns"].median()
#   bars_d = ax.bar(
#       [draw_pos],
#       [draw_median],
#       width,
#       label="Draw",
#       color="#8C8C8C",
#   )
#   ax.bar_label(bars_d, fmt="{:.1f}", padding=3, fontsize=9)
#   all_xticks = list(x) + [draw_pos]
#   all_xticklabels = [s.capitalize() for s in decisive_statuses] + ["Draw"]
# else:
#   all_xticks = list(x)
#   all_xticklabels = [s.capitalize() for s in decisive_statuses]

# ax.bar_label(bars_w, fmt="{:.1f}", padding=3, fontsize=9)
# ax.bar_label(bars_b, fmt="{:.1f}", padding=3, fontsize=9)

# overall_median = df["turns"].median()
# ax.axhline(
#     overall_median,
#     color="black",
#     linestyle="--",
#     linewidth=1,
#     label=f"Baseline Median ({overall_median:.1f} turns)",
# )

# ax.set_xticks(all_xticks)
# ax.set_xticklabels(all_xticklabels)
# ax.set_xlabel("Victory Status (How the Game Ended)")
# ax.set_ylabel("Median Game Length (Turns / Half-Moves)")
# ax.set_title("Median Game Length by Victory Status and Match Winner")
# ax.legend()
# ax.grid(axis="y", linestyle=":", alpha=0.5)
# plt.tight_layout()
# plt.show()

#------------------------------------------------------------------------- win rate for white by rating of player
# df_skill = df.copy()
# if "avg_rating" not in df_skill.columns:
#   df_skill["avg_rating"] = df_skill[["white_rating", "black_rating"]].mean(
#       axis=1
#   )

# bins = [0, 1200, 1400, 1600, 1800, 2000, 3500]
# labels = ["<1200", "1200–1399", "1400–1599", "1600–1799", "1800–1999", "2000+"]
# df_skill["rating_bracket"] = pd.cut(
#     df_skill["avg_rating"], bins=bins, labels=labels, right=False
# )

# skill_stats = (
#     df_skill.groupby("rating_bracket", observed=False)
#     .agg(
#         games=("winner", "count"),
#         white_win_rate=("winner", lambda s: (s == "white").mean()),
#         black_win_rate=("winner", lambda s: (s == "black").mean()),
#         draw_rate=("winner", lambda s: (s == "draw").mean()),
#     )
#     .query("games >= 30")
# )

# baseline_white = (df_skill["winner"] == "white").mean()

# fig, ax = plt.subplots(figsize=(8.8, 4.6))
# x = np.arange(len(skill_stats))

# ax.plot(
#     x,
#     skill_stats["white_win_rate"],
#     marker="o",
#     linewidth=2.2,
#     color="#4C72B0",
#     label="White Win Rate",
# )
# ax.axhline(
#     0.50,
#     color="gray",
#     linestyle=":",
#     linewidth=1,
#     label="50% Parity",
# )
# ax.axhline(
#     baseline_white,
#     color="black",
#     linestyle="--",
#     linewidth=1,
#     label=f"Dataset Baseline ({baseline_white:.1%})",
# )

# for idx, (rate, n) in enumerate(
#     zip(skill_stats["white_win_rate"], skill_stats["games"])
# ):
#   ax.annotate(
#       f"{rate:.1%}\n(n={n})",
#       (idx, rate),
#       textcoords="offset points",
#       xytext=(0, 8),
#       ha="center",
#       fontsize=8.5,
#   )

# ax.set_xticks(x)
# ax.set_xticklabels(skill_stats.index)
# ax.set_ylim(0.35, 0.65)
# ax.set_xlabel("Average Game Rating Bracket")
# ax.set_ylabel("White Win Rate")
# ax.set_title("White Win Rate Across Skill Levels")
# ax.legend(loc="lower right")
# ax.grid(True, linestyle=":", alpha=0.5)
# plt.tight_layout()
# plt.show()

#---------------------------------------------------------------------------------- how many moves of theory do players play
df_ply = df.dropna(subset=["opening_ply", "white_rating", "black_rating"]).copy()
df_ply["avg_rating"] = df_ply[["white_rating", "black_rating"]].mean(axis=1)

bins = [0, 1200, 1400, 1600, 1800, 2000, 3500]
labels = ["<1200", "1200–1399", "1400–1599", "1600–1799", "1800–1999", "2000+"]
df_ply["rating_bracket"] = pd.cut(
    df_ply["avg_rating"], bins=bins, labels=labels, right=False
)

ply_stats = (
    df_ply.groupby("rating_bracket", observed=False)["opening_ply"]
    .agg(games="count", median_ply="median", mean_ply="mean")
    .query("games >= 30")
)

overall_median_ply = df_ply["opening_ply"].median()

fig, ax = plt.subplots(figsize=(8.8, 4.6))
x = np.arange(len(ply_stats))
bars = ax.bar(x, ply_stats["median_ply"], width=0.55, color="#55A868")

ax.axhline(
    overall_median_ply,
    color="black",
    linestyle="--",
    linewidth=1,
    label=f"Overall Median ({overall_median_ply:.1f} plies)",
)
ax.bar_label(bars, fmt="{:.1f}", padding=3, fontsize=9)

ax.set_xticks(x)
ax.set_xticklabels(ply_stats.index)
ax.set_xlabel("Average Game Rating Bracket")
ax.set_ylabel("Median Opening Depth (Plies / Half-Moves)")
ax.set_title("Named Opening Theory Depth ('opening_ply') by Skill Level")
ax.legend()
ax.grid(axis="y", linestyle=":", alpha=0.5)
plt.tight_layout()
plt.show()
