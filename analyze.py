"""Phase 2: metadata-only analysis of a catalog CSV made by catalog.py. Needs pandas.

  python analyze.py trailers_mtgc.csv        # writes analysis_trailers_mtgc.md
  python analyze.py --test                   # offline self-check
"""
import os, re, sys
import pandas as pd


def seconds(iso):
    """YouTube ISO 8601 duration (PT1M54S) -> seconds."""
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", str(iso))
    if not m:
        return None
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def md(df, floatfmt="{:.0f}"):
    """DataFrame -> markdown table (no tabulate dependency)."""
    df = df.reset_index()
    cell = lambda v: floatfmt.format(v) if isinstance(v, float) else str(v)
    lines = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def load(path):
    df = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    df["year"] = pd.to_numeric(df["release_date"].str[:4], errors="coerce")
    df["secs"] = df["duration"].map(seconds)
    df["views"] = pd.to_numeric(df["views"], errors="coerce")
    for k in ("budget", "revenue"):
        df[k] = pd.to_numeric(df[k], errors="coerce").where(lambda s: s > 0)
    rel = pd.to_datetime(df["release_date"], errors="coerce")
    up = pd.to_datetime(df["uploaded"], errors="coerce", utc=True).dt.tz_localize(None)
    df["lag_days"] = (up - rel).dt.days  # negative = uploaded before release
    df["official"] = df["official"] == "True"
    return df


def explode(df, col):
    return df.assign(**{col: df[col].str.split("; ")}).explode(col).query(f"{col} != ''")


def pairs(df, a, b, n=15):
    films = df.drop_duplicates("imdb_id")
    p = explode(explode(films, a), b)
    return (p.groupby([a, b])["imdb_id"].nunique().rename("films")
            .sort_values(ascending=False).head(n).to_frame())


def report(df):
    live = df[df["yt_status"] == "live"]
    tr = live[(live["video_type"] == "Trailer") & live["official"] & live["secs"].between(30, 600)]
    films = df.drop_duplicates("imdb_id")
    out = ["# Trailer catalog: metadata analysis", "",
           f"{len(df):,} trailers/teasers for {films['imdb_id'].nunique():,} films "
           f"({int(df['year'].min())}–{int(df['year'].max())}); {len(live):,} live on YouTube. "
           "Durations use official, live trailers of 30 s–10 min only.", ""]

    out += ["## 1. Trailer length by release year (official trailers, seconds)", "",
            md(tr.groupby("year")["secs"].agg(trailers="count", median="median", p90=lambda s: s.quantile(.9))), ""]

    g = explode(tr, "genres")
    out += ["## 2. Trailer length by genre (official trailers, seconds)", "",
            md(g.groupby("genres")["secs"].agg(trailers="count", median="median")
               .query("trailers >= 50").sort_values("median")), ""]

    ge = explode(df, "genres")
    per = ge.groupby("genres").agg(films=("imdb_id", "nunique"), videos=("youtube_id", "count"),
                                   teaser_share=("video_type", lambda s: (s == "Teaser").mean() * 100))
    per["videos_per_film"] = per["videos"] / per["films"]
    out += ["## 3. Teasers and number of videos by genre", "",
            md(per.query("films >= 100").sort_values("teaser_share", ascending=False), "{:.1f}"), ""]

    out += ["## 4. Recurring director–cinematographer pairs (distinct films)", "",
            md(pairs(df, "director", "cinematographer")), "",
            "## 5. Recurring director–composer pairs (distinct films)", "",
            md(pairs(df, "director", "composer")), ""]

    top = live["channel"].value_counts().head(12).index
    ch = live[live["channel"].isin(top)].groupby("channel").agg(
        videos=("youtube_id", "count"), official_pct=("official", lambda s: s.mean() * 100),
        teaser_pct=("video_type", lambda s: (s == "Teaser").mean() * 100),
        median_secs=("secs", "median"), median_views=("views", "median"))
    out += ["## 6. Top channels", "", md(ch.sort_values("videos", ascending=False)), ""]

    lag = live[live["official"] & (live["year"] >= 2008)]
    out += ["## 7. When trailers were uploaded vs. release (official, films 2008+)", "",
            "Negative days = uploaded before release. Large positive values are archive re-uploads or re-release trailers.", "",
            md(lag.groupby("year")["lag_days"].agg(
                videos="count", median_days="median",
                pct_before_release=lambda s: (s < 0).mean() * 100)), ""]

    best = (live[live["official"]].sort_values("views", ascending=False).drop_duplicates("imdb_id"))
    corr = lambda col: best[["views", col]].dropna().corr(method="spearman").iloc[0, 1]
    n = lambda col: best[["views", col]].dropna().shape[0]
    out += ["## 8. Trailer views vs. money (most-viewed official trailer per film)", "",
            f"- Spearman correlation, views vs. budget: **{corr('budget'):.2f}** (n={n('budget'):,})",
            f"- Spearman correlation, views vs. revenue: **{corr('revenue'):.2f}** (n={n('revenue'):,})",
            "- Caveat: views also depend on upload date, channel size and re-uploads; this is correlation only.", "",
            md(explode(best, "genres").groupby("genres")["views"].agg(films="count", median_views="median")
               .query("films >= 100").sort_values("median_views", ascending=False)), ""]
    return "\n".join(out)


def selftest():
    assert seconds("PT1M54S") == 114 and seconds("PT2M") == 120 and seconds("PT45S") == 45
    assert seconds("PT1H2M3S") == 3723 and seconds("P1DT1S") == 86401 and seconds("") is None
    df = pd.DataFrame({"imdb_id": ["a", "a", "b"], "director": ["D1; D2", "D1; D2", "D1"],
                       "cinematographer": ["C", "C", "C"]})
    assert pairs(df, "director", "cinematographer")["films"].to_dict() == {("D1", "C"): 2, ("D2", "C"): 1}
    print("self-check ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    else:
        src = sys.argv[1]
        dst = f"analysis_{os.path.splitext(os.path.basename(src))[0]}.md"
        with open(dst, "w", encoding="utf-8") as f:
            f.write(report(load(src)))
        print(f"wrote {dst}")
