"""Cut the study region out of the global Sentinel-1 vessel detections (Paolo et al. 2024).

Download industrial_vessels_v20240102.csv.zip from https://doi.org/10.6084/m9.figshare.24309475
(1.7 GB, CC BY-NC 4.0), then:  python scripts/filter_detections.py path/to/file.zip
Writes results/detections.json with the counts used on the site.
"""
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

LAT, LON = (4, 7), (106, 110)


def main(path):
    n = fishing = dark = 0
    seen = set()
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as f:
        for r in csv.DictReader(io.TextIOWrapper(f, "utf-8")):
            if not (LAT[0] <= float(r["lat"]) <= LAT[1] and LON[0] <= float(r["lon"]) <= LON[1]):
                continue
            n += 1
            if r["fishing_score"] and float(r["fishing_score"]) > 0.5:
                fishing += 1
                seen.add(r["scene_id"])
                dark += r["matched_category"].startswith("unmatched")
    out = dict(detections=n, likely_fishing=fishing, no_ais_match=dark, scenes_with_fishing=len(seen))
    Path(__file__).resolve().parents[1].joinpath("results", "detections.json").write_text(json.dumps(out, indent=1))
    print(out)


if __name__ == "__main__":
    main(sys.argv[1])
