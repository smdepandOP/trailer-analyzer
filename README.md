# Trailer Analyzer

Builds a verified catalog of **official Hollywood movie trailers** with their metadata, as phase 0 of a larger study of film grammar: do emotional beats (confession, rage, grief…) consistently map to camera choices (close-up, low angle…), lighting and music across genres, directors and eras?

## How verification works

Fan-made "concept trailers" and fake films are filtered out by starting from movies, not from YouTube search:

1. **TMDb** (The Movie Database) confirms the movie exists (TMDb + IMDb IDs).
2. TMDb lists that movie's YouTube Trailers/Teasers and flags which are **official**. All are kept with an `official` column: older films rarely carry the flag (in a 50-film test, 26 films had trailers but none flagged), so filter on `official` and `channel` when it matters. Note that re-release/restoration trailers can be official too; use `video_name` and `uploaded` to separate them from original marketing.
3. **YouTube Data API** (optional) confirms the video is still live and adds channel, upload date, duration, views and likes.

## Output

`trailers_<...>.csv`, one row per trailer:

| Movie | Crew & cast | Trailer |
|---|---|---|
| tmdb_id, imdb_id, title, release_date, runtime | director, cinematographer, composer | video_type, video_name, official, youtube_id, url |
| genres, studios, budget, revenue, poster, overview | top 5 cast | yt_status, channel, uploaded, duration, views, likes *(with YouTube key)* |

## Usage

Needs Python 3.8+, no packages to install. Get a free [TMDb API key](https://www.themoviedb.org/settings/api); a [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com) key is optional.

Put your keys in a `.env` file next to `catalog.py` (it's gitignored, so it never gets committed):

```powershell
Copy-Item .env.example .env
notepad .env                        # fill in TMDB_API_KEY (and optionally YOUTUBE_API_KEY), save
```

Real environment variables, if set, take priority over `.env`.

```powershell
python catalog.py 2023 2023         # every US theatrical release in 2023
python catalog.py 2010 2024 2       # first 2 pages (40 movies) per year: quick test
python catalog.py --ids mtgc.csv    # seed from any file containing IMDb ids
python catalog.py --test            # offline self-check
```

### Seeding from Trailers12k

[Trailers12k](https://richardtml.github.io/trailers12k) lists 12,000 films with hand-verified trailers. Download `mtgc.csv` from [Zenodo](https://zenodo.org/records/5716410) and run `python catalog.py --ids mtgc.csv`. The script reads only the IMDb IDs and re-fetches current metadata and official trailers from TMDb. Trailers12k is licensed CC BY-NC-SA 4.0 (non-commercial).

## Prior work

- Trailer datasets: [Trailers12k](https://arxiv.org/abs/2210.07983v2), [Moviescope](https://ar5iv.arxiv.org/html/1908.03180), [MovieNet](https://arxiv.org/pdf/2007.10937)
- Shot labels: [MovieShots](https://astro.paperswithcode.com/dataset/movieshots) (scale, movement), [CineScale2](https://data.mendeley.com/datasets/h4n3gn93gz) (camera angle), [AVE](https://github.com/dawitmureja/AVE) (8 cinematography properties)
- Shot length: [Cinemetrics](https://cinemetrics.uchicago.edu/)

## Roadmap

1. **Catalog** official trailers + metadata: `catalog.py`
2. **Metadata analysis**: trailer length, release timing, crew networks, genre trends: `analyze.py` (needs `pandas`). Results for the Trailers12k catalog (17,762 trailers, 10,372 films): [analysis_trailers_mtgc.md](analysis_trailers_mtgc.md)
3. **Shot-level analysis**
   - 3a *(done)*: shot scale + camera movement from [MovieShots](https://movienet.github.io/projects/eccv20shot.html) labels (non-commercial), joined by IMDb ID: `shots.py` (needs `pandas`). Download `v1_full_trailer.json` and `v2_full_trailer.json` from its Drive folder into `data/movieshots/`, then `python shots.py data/movieshots trailers_*.csv`. Writes `shots_catalog.csv` with a `needs_analysis` flag for trailers that have no labels. Results: [analysis_shots.md](analysis_shots.md)
   - 3b *(analyzer built)*: `analyze_video.py` runs on local video files you legally have (`pip install opencv-python`). It detects cuts and, per shot, estimates scale from face size, camera movement from optical flow, and brightness/contrast/saturation/warmth, using MovieShots' label names. Name files with the IMDb ID (e.g. `tt0111161_trailer.mp4`) and run `python analyze_video.py <folder>` to write `video_shots.csv`. The thresholds are not calibrated yet. Camera angle and music are not covered yet.
   - 3c: emotional beat vs. camera grammar on full scenes, always against a neutral-scene baseline
4. Extend to full films, music videos and posters

## Data terms

This product uses the TMDb API but is not endorsed or certified by TMDb. Video data comes from the YouTube Data API. This repo stores only links and metadata, no videos.
