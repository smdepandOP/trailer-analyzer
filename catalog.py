"""Build a CSV catalog of official Hollywood trailers.

TMDb verifies the movie exists and marks which YouTube trailers are official.
YouTube (optional) confirms the video is still live and adds channel/views.

Usage (PowerShell):
  copy .env.example to .env and put your keys in it (TMDB_API_KEY required, YOUTUBE_API_KEY optional)
  python catalog.py 2023 2023      # every US theatrical release in 2023
  python catalog.py 2010 2024 2    # first 2 pages (40 movies) per year: quick test
  python catalog.py --ids mtgc.csv # seed from any file of IMDb ids (Trailers12k, ~12k older films)
  python catalog.py --test         # offline self-check

Trailers12k ids: https://zenodo.org/records/5716410 (mtgc.csv, or metadata.json inside
metadata.tar.gz). License CC BY-NC-SA 4.0: non-commercial use only.
"""
import csv, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

TMDB = "https://api.themoviedb.org/3"
YT = ["yt_status", "channel", "uploaded", "duration", "views", "likes"]


def load_env(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")):
    """Read KEY=value lines from .env; real environment variables win."""
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as f:  # -sig: Notepad may add a BOM
            for line in f:
                k, sep, v = line.strip().partition("=")
                if sep and not k.startswith("#"):
                    os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


def get(url, params):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url + "?" + urllib.parse.urlencode(params), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                raise
            time.sleep(2 ** attempt)  # rate limited or server hiccup
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(2 ** attempt)  # network blip
    raise RuntimeError(f"gave up after retries: {url}")  # url only: never print the key


def names(items, n=None):
    return "; ".join(i["name"] for i in items[:n])


def rows(m):
    """One row per YouTube trailer/teaser of a TMDb movie (details + videos + credits)."""
    crew = lambda job: names([c for c in m["credits"]["crew"] if c["job"] == job])
    base = {
        "tmdb_id": m["id"], "imdb_id": m.get("imdb_id") or "", "title": m["title"],
        "release_date": m.get("release_date", ""), "runtime": m.get("runtime") or "",
        "genres": names(m.get("genres", [])),
        "director": crew("Director"), "cinematographer": crew("Director of Photography"),
        "composer": crew("Original Music Composer"),
        "cast": names(m["credits"]["cast"], 5),
        "studios": names(m.get("production_companies", [])),
        "budget": m.get("budget") or "", "revenue": m.get("revenue") or "",
        "poster": "https://image.tmdb.org/t/p/original" + m["poster_path"] if m.get("poster_path") else "",
        "overview": m.get("overview", ""),
    }
    for v in m["videos"]["results"]:
        # unofficial kept: older films rarely get TMDb's official flag; filter on the column instead
        if v["site"] == "YouTube" and v["type"] in ("Trailer", "Teaser"):
            yield {**base, "video_type": v["type"], "video_name": v["name"], "official": v["official"],
                   "youtube_id": v["key"],
                   "url": "https://www.youtube.com/watch?v=" + v["key"]}


def add_youtube(out, key):
    for i in range(0, len(out), 50):  # API takes 50 ids per call
        batch = out[i:i + 50]
        items = get("https://www.googleapis.com/youtube/v3/videos", {
            "part": "snippet,contentDetails,statistics", "key": key,
            "id": ",".join(r["youtube_id"] for r in batch)})["items"]
        found = {it["id"]: it for it in items}
        for r in batch:
            it = found.get(r["youtube_id"])
            r["yt_status"] = "live" if it else "unavailable"  # deleted, private or region-blocked
            if it:
                r.update(channel=it["snippet"]["channelTitle"], uploaded=it["snippet"]["publishedAt"],
                         duration=it["contentDetails"]["duration"],
                         views=it["statistics"].get("viewCount", ""), likes=it["statistics"].get("likeCount", ""))


def add_movie(out, key, tmdb_id):
    movie = get(f"{TMDB}/movie/{tmdb_id}", {"api_key": key, "append_to_response": "videos,credits"})
    out.update((r["youtube_id"], r) for r in rows(movie))  # keyed by video: dedupes repeats


def imdb_ids(text):
    return list(dict.fromkeys(re.findall(r"\btt\d{7,8}\b", text)))  # unique, in file order


def main(start, end, max_pages=500):
    key = os.environ["TMDB_API_KEY"]
    out = {}
    for year in range(start, end + 1):
        page, last = 1, 1
        while page <= last:
            d = get(TMDB + "/discover/movie", {
                "api_key": key, "primary_release_year": year, "with_origin_country": "US",
                "region": "US", "with_release_type": 3, "sort_by": "popularity.desc", "page": page})
            last = min(d["total_pages"], max_pages, 500)  # TMDb caps discover at 500 pages
            for m in d["results"]:
                add_movie(out, key, m["id"])
            print(f"{year} page {page}/{last}: {len(out)} trailers", file=sys.stderr)
            page += 1
    write(out, f"trailers_{start}_{end}.csv")


def from_ids(path):
    """Seed from any file of IMDb ids (e.g. Trailers12k's mtgc.csv or metadata.json)."""
    key = os.environ["TMDB_API_KEY"]
    with open(path, encoding="utf-8", errors="ignore") as f:
        ids = imdb_ids(f.read())
    out, missing, failed = {}, 0, []
    for i, tt in enumerate(ids, 1):
        try:
            found = get(f"{TMDB}/find/{tt}", {"api_key": key, "external_source": "imdb_id"})["movie_results"]
            if found:
                add_movie(out, key, found[0]["id"])
            else:
                missing += 1
        except (urllib.error.URLError, RuntimeError, KeyError) as e:  # one bad film must not kill a long run
            failed.append(tt)
            print(f"{tt} failed: {e}", file=sys.stderr)
        if i % 100 == 0 or i == len(ids):
            print(f"{i}/{len(ids)} ids: {len(out)} trailers, {missing} not on TMDb, {len(failed)} failed",
                  file=sys.stderr)
    if failed:
        print("failed ids (re-run with a file of these):", " ".join(failed), file=sys.stderr)
    write(out, f"trailers_{os.path.splitext(os.path.basename(path))[0]}.csv")


def write(out, path):
    out = list(out.values())
    if not out:
        sys.exit("no trailers found")
    yt_key = os.environ.get("YOUTUBE_API_KEY")
    if yt_key:
        try:
            add_youtube(out, yt_key)
        except (urllib.error.URLError, RuntimeError, KeyError) as e:  # still save the TMDb data
            print(f"YouTube step failed, writing without it: {e}", file=sys.stderr)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:  # BOM so Excel shows accents
        w = csv.DictWriter(f, [k for k in out[0] if k not in YT] + (YT if yt_key else []), restval="")
        w.writeheader()
        w.writerows(out)
    print(f"wrote {len(out)} rows to {path}", file=sys.stderr)


def selftest():
    m = {"id": 1, "imdb_id": "tt1", "title": "X", "poster_path": "/p.jpg",
         "genres": [{"name": "Drama"}, {"name": "Thriller"}],
         "credits": {"cast": [{"name": f"A{i}"} for i in range(8)],
                     "crew": [{"name": "D", "job": "Director"}, {"name": "C", "job": "Director of Photography"}]},
         "videos": {"results": [
             {"site": "YouTube", "official": True, "type": "Trailer", "name": "Official Trailer", "key": "abc"},
             {"site": "YouTube", "official": False, "type": "Trailer", "name": "Fan cut", "key": "fan"},
             {"site": "YouTube", "official": True, "type": "Featurette", "name": "BTS", "key": "bts"},
             {"site": "Vimeo", "official": True, "type": "Trailer", "name": "T", "key": "vim"}]}}
    r = list(rows(m))
    assert [(x["youtube_id"], x["official"]) for x in r] == [("abc", True), ("fan", False)], r
    assert r[0]["genres"] == "Drama; Thriller" and r[0]["cast"] == "A0; A1; A2; A3; A4"
    assert r[0]["director"] == "D" and r[0]["cinematographer"] == "C" and r[0]["composer"] == ""
    assert imdb_ids('mid,action\ntt0347149,1\ntt12345678,0\ntt0347149,1\n{"x":"att1234567"} tt123') \
        == ["tt0347149", "tt12345678"]
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, ".env")
        with open(p, "w", encoding="utf-8-sig") as f:
            f.write('# comment\nCATALOG_T1 = "abc123"\nCATALOG_T2=x=y\nnot a pair\n')
        os.environ["CATALOG_T2"] = "keep"
        load_env(p)
        assert os.environ.pop("CATALOG_T1") == "abc123" and os.environ.pop("CATALOG_T2") == "keep"
    print("self-check ok")


if __name__ == "__main__":
    load_env()
    if sys.argv[1:] == ["--test"]:
        selftest()
    elif sys.argv[1:2] == ["--ids"]:
        from_ids(sys.argv[2])
    else:
        main(*map(int, sys.argv[1:4]))
