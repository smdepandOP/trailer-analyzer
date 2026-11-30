"""Phase 3a: shot scale + camera movement from MovieShots labels, joined to the catalog by IMDb id.

  python shots.py data/movieshots trailers_mtgc.csv [more catalog CSVs...]
  python shots.py --test

Writes:
  shots_catalog.csv   catalog rows + labeled_shots + needs_analysis (True = no labels: download/analyze later)
  analysis_shots.md   shot scale/movement by genre, period, director, cinematographer

MovieShots (https://movienet.github.io/projects/eccv20shot.html) is non-commercial only.
"""
import glob, json, os, sys
import pandas as pd
from analyze import explode, md

SCALE = ["ECS", "CS", "MS", "FS", "LS"]  # extreme close-up -> long shot
MOVE = ["Static", "Motion", "Push", "Pull", "Multi_movement"]  # Motion = pan/tilt


def load_shots(folder):
    rows = []
    for p in sorted(glob.glob(os.path.join(folder, "v*_full_trailer.json"))):
        with open(p, encoding="utf-8") as f:
            for tt, shots in json.load(f).items():
                for sid, s in shots.items():
                    rows.append({"imdb_id": tt, "shot": sid, "scale": s.get("scale", {}).get("label"),
                                 "movement": s.get("movement", {}).get("label")})
    return pd.DataFrame(rows).drop_duplicates(["imdb_id", "shot"])  # v1 wins over v2 add-ons


def load_catalog(paths):
    df = pd.concat([pd.read_csv(p, encoding="utf-8-sig", dtype=str, keep_default_na=False) for p in paths])
    return df.drop_duplicates("youtube_id")


def shares(df, by, col, order, min_n):
    """Row % of each label per group, groups with >= min_n labeled shots."""
    d = df[df[col].notna()]
    t = pd.crosstab(d[by], d[col], normalize="index").reindex(columns=order, fill_value=0) * 100
    t.insert(0, "shots", d.groupby(by)[col].count())
    return t[t["shots"] >= min_n]


def closeups(t):
    t = t.assign(closeup_pct=t["ECS"] + t["CS"])
    return t.sort_values("closeup_pct", ascending=False)


def report(cat, shots):
    films = cat.drop_duplicates("imdb_id")[["imdb_id", "title", "release_date", "genres", "director", "cinematographer"]]
    y = pd.to_numeric(films["release_date"].str[:4], errors="coerce").floordiv(5).mul(5)
    films = films.assign(period=y.map(lambda v: f"{v:.0f}–{(v + 4) % 100:02.0f}" if v == v else "?"))  # 2010–14
    s = shots.merge(films, on="imdb_id")
    labeled = films["imdb_id"].isin(shots["imdb_id"])
    out = ["# Shot-level analysis (MovieShots labels)", "",
           f"- Catalog films: {len(films):,}; with MovieShots labels: {labeled.sum():,}; "
           f"**needs download/analysis: {(~labeled).sum():,}** (marked `needs_analysis` in shots_catalog.csv)",
           f"- Labeled shots joined: {len(s):,} (scale: {s['scale'].notna().sum():,}, movement: {s['movement'].notna().sum():,})",
           "- Scale: ECS extreme close-up, CS close-up, MS medium, FS full, LS long. Movement: Motion = pan/tilt.",
           "- **Caveat:** MovieShots sampled shots to roughly balance the classes, so absolute shares are not how "
           "trailers are really cut. Compare groups against each other, not against 20%.",
           "- Labels describe MovieNet's copy of each film's trailer, which may differ from the YouTube videos in the catalog.", ""]

    g = explode(s, "genres")
    out += ["## 1. Shot scale by genre (% of shots)", "", md(closeups(shares(g, "genres", "scale", SCALE, 300))), ""]
    out += ["## 2. Shot scale by period (% of shots)", "", md(shares(s, "period", "scale", SCALE, 300)), ""]
    out += ["## 3. Camera movement by genre (% of shots)", "",
            md(shares(g, "genres", "movement", MOVE, 300).sort_values("Static")), ""]
    for who in ("director", "cinematographer"):
        t = closeups(shares(explode(s, who), who, "scale", SCALE, 25))
        out += [f"## {4 if who == 'director' else 5}. {who.title()}s with 25+ labeled shots: most close-ups and widest", "",
                f"{len(t)} {who}s qualify.", "", md(t.head(10)), "", md(t.tail(10).iloc[::-1]), ""]
    return "\n".join(out)


def selftest():
    df = pd.DataFrame({"g": ["a"] * 4 + ["b"] * 2, "scale": ["CS", "CS", "LS", None, "ECS", "MS"]})
    t = shares(df, "g", "scale", SCALE, 2)
    assert t.loc["a", "shots"] == 3 and round(t.loc["a", "CS"]) == 67 and t.loc["b", "ECS"] == 50
    assert closeups(t).index[0] == "a"  # a: 66.7% vs b: 50%
    print("self-check ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        shots, cat = load_shots(sys.argv[1]), load_catalog(sys.argv[2:])
        n = shots.groupby("imdb_id").size()
        cat["labeled_shots"] = cat["imdb_id"].map(n).fillna(0).astype(int)
        cat["needs_analysis"] = cat["labeled_shots"] == 0
        cat.to_csv("shots_catalog.csv", index=False, encoding="utf-8-sig")
        with open("analysis_shots.md", "w", encoding="utf-8") as f:
            f.write(report(cat, shots))
        print(f"wrote shots_catalog.csv ({len(cat):,} rows, {cat['needs_analysis'].sum():,} need analysis) and analysis_shots.md")
