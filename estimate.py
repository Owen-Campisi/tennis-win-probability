from tennis_match import match_win
import pandas as pd

files = ["to-2009", "2010s", "2020s"]
pts = pd.concat(
    [pd.read_csv(f"data/charting-m-points-{f}.csv", low_memory=False) for f in files],
    ignore_index=True,
)

print(len(pts))
print(pts[["match_id", "Pts", "Svr", "PtWinner"]].head(10))

pts["n1"] = pts["Svr"] == 1                          # Player 1 served and won
pts["w1"] = pts["n1"] & (pts["PtWinner"] == 1)       
pts["n2"] = pts["Svr"] == 2                       # Player 2 served and won
pts["w2"] = pts["n2"] & (pts["PtWinner"] == 2)    

serve = pts.groupby("match_id")[["n1", "w1", "n2", "w2"]].sum()

print(len(serve))
print(serve.head())
won = serve["w1"].sum() + serve["w2"].sum()
played = serve["n1"].sum() + serve["n2"].sum()
tour_avg = won / played

print(tour_avg)
def shrunk(won, played, avg, K=1200):
    return (won + K*avg) / (played + K)


print(shrunk(4, 4, 0.64))
print(shrunk(3500, 5000, 0.64))
import csv

matches = pd.read_csv("data/charting-m-matches.csv",
                      quoting=csv.QUOTE_NONE, on_bad_lines="skip")
matches = matches.drop_duplicates("match_id").set_index("match_id")

serve = serve.join(matches[["Player 1", "Player 2", "Best of"]], how="inner")

print(len(serve))
print(serve.head())
s_won, s_played = {}, {}
r_won, r_played = {}, {}
pa_list, pb_list = [], []
t_won, t_played = 0, 0

for a, b, n1, w1, n2, w2 in zip(serve["Player 1"], serve["Player 2"],
                                serve["n1"], serve["w1"], serve["n2"], serve["w2"]):
    if t_played > 0:
        tour_avg = t_won / t_played
    else:
        tour_avg = 0.64

    ret_a = shrunk(r_won.get(a, 0), r_played.get(a, 0), 1 - tour_avg)
    ret_b = shrunk(r_won.get(b, 0), r_played.get(b, 0), 1 - tour_avg)
    pa_list.append(shrunk(s_won.get(a, 0), s_played.get(a, 0), tour_avg) - (ret_b - (1 - tour_avg)))
    pb_list.append(shrunk(s_won.get(b, 0), s_played.get(b, 0), tour_avg) - (ret_a - (1 - tour_avg)))

    s_won[a] = s_won.get(a, 0) + w1
    s_played[a] = s_played.get(a, 0) + n1
    s_won[b] = s_won.get(b, 0) + w2
    s_played[b] = s_played.get(b, 0) + n2

    r_won[a] = r_won.get(a, 0) + n2 - w2
    r_played[a] = r_played.get(a, 0) + n2
    r_won[b] = r_won.get(b, 0) + n1 - w1
    r_played[b] = r_played.get(b, 0) + n1

    t_won = t_won + w1 + w2
    t_played = t_played + n1 + n2

serve["pa"] = pa_list
serve["pb"] = pb_list
print(serve[["pa", "pb"]].head(4))
preds = []
for pa, pb, best_of in zip(serve["pa"], serve["pb"], serve["Best of"]):
    if best_of == "5":
        need = 3
    else:
        need = 2
    preds.append(match_win(pa, pb, need=need))

serve["pred"] = preds
print(serve[["Player 1", "Player 2", "pred"]].tail(6).to_string())

pts["Pt"] = pd.to_numeric(pts["Pt"])
last = pts.sort_values(["match_id", "Pt"]).groupby("match_id")["PtWinner"].last()
serve["won"] = (last == 1).astype(int)     # 1 if Player 1 won, 0 if not

recent = serve[serve.index >= "2020"]
brier = ((recent["pred"] - recent["won"]) ** 2).mean()
print(len(recent), brier)

groups = pd.cut(recent["pred"], [i / 10 for i in range(11)])
table = recent.groupby(groups, observed=True).agg(
    said=("pred", "mean"),
    happened=("won", "mean"),
    matches=("won", "size"),
)
print(table.round(3))
import matplotlib.pyplot as plt

plt.figure(figsize=(5, 5))
plt.plot([0, 1], [0, 1], linestyle="--", color="gray")
plt.scatter(table["said"], table["happened"])
plt.xlabel("Model said")
plt.ylabel("Actually happened")
plt.savefig("figures/calibration.png", dpi=200)
