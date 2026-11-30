# Shot-level analysis (MovieShots labels)

- Catalog films: 14,363; with MovieShots labels: 5,714; **needs download/analysis: 8,649** (marked `needs_analysis` in shots_catalog.csv)
- Labeled shots joined: 24,017 (scale: 23,562, movement: 24,017)
- Scale: ECS extreme close-up, CS close-up, MS medium, FS full, LS long. Movement: Motion = pan/tilt.
- **Caveat:** MovieShots sampled shots to roughly balance the classes, so absolute shares are not how trailers are really cut. Compare groups against each other, not against 20%.
- Labels describe MovieNet's copy of each film's trailer, which may differ from the YouTube videos in the catalog.

## 1. Shot scale by genre (% of shots)

| genres | shots | ECS | CS | MS | FS | LS | closeup_pct |
|---|---|---|---|---|---|---|---|
| Horror | 2752 | 33 | 21 | 18 | 17 | 11 | 54 |
| Mystery | 1052 | 27 | 25 | 18 | 16 | 15 | 51 |
| Thriller | 3945 | 27 | 23 | 17 | 18 | 15 | 50 |
| TV Movie | 429 | 19 | 29 | 24 | 16 | 12 | 48 |
| Science Fiction | 1245 | 25 | 22 | 16 | 18 | 19 | 47 |
| Crime | 1746 | 20 | 23 | 20 | 21 | 16 | 44 |
| Drama | 9757 | 19 | 24 | 23 | 19 | 15 | 43 |
| Romance | 3123 | 15 | 26 | 26 | 19 | 13 | 41 |
| Fantasy | 850 | 19 | 19 | 21 | 24 | 17 | 38 |
| Music | 1098 | 19 | 19 | 24 | 23 | 15 | 38 |
| Action | 2806 | 17 | 21 | 18 | 25 | 19 | 38 |
| Family | 1215 | 14 | 24 | 22 | 24 | 16 | 37 |
| Comedy | 6521 | 12 | 25 | 29 | 22 | 12 | 37 |
| Documentary | 5004 | 23 | 13 | 16 | 21 | 27 | 37 |
| History | 781 | 16 | 19 | 20 | 25 | 20 | 35 |
| War | 391 | 15 | 19 | 20 | 26 | 20 | 34 |
| Adventure | 1542 | 14 | 15 | 17 | 23 | 30 | 30 |

## 2. Shot scale by period (% of shots)

| period | shots | ECS | CS | MS | FS | LS |
|---|---|---|---|---|---|---|
| 2010–14 | 12729 | 22 | 21 | 21 | 20 | 16 |
| 2015–19 | 10775 | 18 | 22 | 22 | 20 | 18 |

## 3. Camera movement by genre (% of shots)

| genres | shots | Static | Motion | Push | Pull | Multi_movement |
|---|---|---|---|---|---|---|
| Action | 2848 | 56 | 37 | 5 | 1 | 1 |
| Adventure | 1564 | 57 | 36 | 5 | 1 | 1 |
| Documentary | 5156 | 59 | 32 | 7 | 2 | 1 |
| Music | 1123 | 61 | 30 | 7 | 2 | 1 |
| History | 798 | 61 | 31 | 6 | 2 | 1 |
| Science Fiction | 1277 | 63 | 29 | 6 | 1 | 1 |
| Crime | 1785 | 63 | 30 | 5 | 1 | 1 |
| Fantasy | 869 | 63 | 29 | 6 | 1 | 0 |
| Thriller | 4015 | 63 | 30 | 5 | 1 | 0 |
| War | 395 | 64 | 30 | 6 | 1 | 0 |
| Family | 1229 | 65 | 30 | 3 | 1 | 0 |
| TV Movie | 436 | 65 | 30 | 4 | 1 | 0 |
| Horror | 2813 | 67 | 27 | 5 | 1 | 0 |
| Mystery | 1082 | 67 | 26 | 5 | 1 | 0 |
| Drama | 9902 | 67 | 28 | 4 | 1 | 0 |
| Romance | 3164 | 69 | 26 | 4 | 1 | 0 |
| Comedy | 6629 | 69 | 25 | 4 | 1 | 0 |

## 4. Directors with 25+ labeled shots: most close-ups and widest

23 directors qualify.

| director | shots | ECS | CS | MS | FS | LS | closeup_pct |
|---|---|---|---|---|---|---|---|
| Domiziano Cristopharo | 28 | 71 | 7 | 4 | 4 | 14 | 79 |
| Doug Campbell | 55 | 40 | 35 | 13 | 9 | 4 | 75 |
| Ben Churchill | 25 | 64 | 8 | 20 | 8 | 0 | 72 |
| Zackary Adler | 28 | 29 | 32 | 18 | 11 | 11 | 61 |
| Mark Atkins | 31 | 29 | 26 | 10 | 13 | 23 | 55 |
| Daniel Augusto | 38 | 37 | 16 | 8 | 11 | 29 | 53 |
| Eduardo Rajabally | 28 | 36 | 14 | 4 | 11 | 36 | 50 |
| Jason Wise | 29 | 38 | 0 | 21 | 3 | 38 | 38 |
| Joe Swanberg | 32 | 34 | 3 | 28 | 16 | 19 | 38 |
| Brian Herzlinger | 31 | 0 | 35 | 39 | 19 | 6 | 35 |

| director | shots | ECS | CS | MS | FS | LS | closeup_pct |
|---|---|---|---|---|---|---|---|
| Severin Frei | 25 | 0 | 8 | 4 | 12 | 76 | 8 |
| Filip Christensen | 37 | 11 | 0 | 3 | 14 | 73 | 11 |
| Murray Wais | 32 | 9 | 3 | 9 | 28 | 50 | 12 |
| Steve Winter | 32 | 9 | 3 | 9 | 28 | 50 | 12 |
| Scott Gaffney | 32 | 9 | 3 | 9 | 28 | 50 | 12 |
| Jared Cohn | 37 | 11 | 16 | 27 | 27 | 19 | 27 |
| Dinesh D'Souza | 36 | 14 | 14 | 22 | 33 | 17 | 28 |
| John Lyde | 68 | 15 | 13 | 16 | 26 | 29 | 28 |
| Rohit Shetty | 25 | 0 | 28 | 16 | 8 | 48 | 28 |
| Josh Lowell | 35 | 20 | 9 | 3 | 9 | 60 | 29 |

## 5. Cinematographers with 25+ labeled shots: most close-ups and widest

37 cinematographers qualify.

| cinematographer | shots | ECS | CS | MS | FS | LS | closeup_pct |
|---|---|---|---|---|---|---|---|
| Sharone Meir | 33 | 45 | 33 | 9 | 6 | 6 | 79 |
| Sean Price Williams | 40 | 52 | 20 | 12 | 5 | 10 | 72 |
| Tobias Datum | 36 | 28 | 39 | 22 | 8 | 3 | 67 |
| Robert Ballo | 36 | 33 | 33 | 17 | 11 | 6 | 67 |
| Brett Pawlak | 33 | 27 | 39 | 15 | 9 | 9 | 67 |
| Doug Emmett | 26 | 50 | 15 | 15 | 12 | 8 | 65 |
| James Laxton | 25 | 8 | 56 | 12 | 12 | 12 | 64 |
| Patrice Lucien Cochet | 34 | 12 | 47 | 29 | 9 | 3 | 59 |
| Luke Bryant | 25 | 28 | 28 | 20 | 24 | 0 | 56 |
| Philip Roy | 34 | 29 | 26 | 12 | 24 | 9 | 56 |

| cinematographer | shots | ECS | CS | MS | FS | LS | closeup_pct |
|---|---|---|---|---|---|---|---|
| Ben Demaree | 40 | 5 | 10 | 22 | 25 | 38 | 15 |
| John Lyde | 59 | 12 | 10 | 15 | 29 | 34 | 22 |
| Laura Beth Love | 45 | 11 | 11 | 20 | 22 | 36 | 22 |
| Richard J. Vialet | 30 | 3 | 27 | 20 | 23 | 27 | 30 |
| Stuart Brereton | 32 | 3 | 28 | 25 | 25 | 19 | 31 |
| Mark Irwin | 25 | 8 | 24 | 20 | 40 | 8 | 32 |
| Elliot Davis | 27 | 11 | 22 | 11 | 26 | 30 | 33 |
| Eben Bolter | 35 | 20 | 14 | 34 | 23 | 9 | 34 |
| Nirav Shah | 29 | 3 | 31 | 31 | 28 | 7 | 34 |
| Robbie Ryan | 77 | 22 | 13 | 27 | 17 | 21 | 35 |
