#!/usr/bin/env python3
"""Distance from each current nest box to the nearest outdoor access point (AP)
drawn on the 2024 ITS map, plus checks of the numbers in docs/uconn-network.md
and the length of a survey route.

Standard library only. Run it with:  python3 -I coverage_check.py
(it reads its input files from its own folder, so give its path when running it
from another folder)
  --out PATH   where to write the per box table (default: coverage_by_box.csv
               next to this script)
  --no-write   print the checks only and write nothing

Inputs, read from this script's folder:
  nest_boxes_vs_its_map.csv  129 box points from Sila's Google map (Oct 21)
  its_black_symbols.csv      the 16 black stars and 8 black arrow shapes on the
                             ITS map (Oct 25). ITS confirmed on Nov 3, 2026 that
                             these symbols are outdoor APs.

Method: great circle distance with the haversine formula on a sphere of radius
6,371,008.8 m (the mean Earth radius). Cross check: Vincenty's formula on the
WGS84 ellipsoid (the Earth model GPS uses). Box numbers were reused, so only
rows with status "current" are used, and boxes are named by number and year.
The distance bands rank boxes for surveying. They are not a range or signal
prediction for any AP.
"""

import argparse
import csv
import itertools
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOXES = HERE / "nest_boxes_vs_its_map.csv"
SYMBOLS = HERE / "its_black_symbols.csv"
R_MEAN = 6371008.8  # m

# Band edges in m. 150 m is the cutoff the Oct 21 comparison used; 285 m is the
# middle of the gap between 272 m and 300 m. No current box is within 10 m of
# either edge, and the map matching is good to about 5 to 10 m.
BAND_EDGES = (150, 285)
BANDS = ("A: under 150 m", "B: 150 to 285 m", "C: 285 m or more")
NO_DATA = "D: no ITS data (outside the map)"

SCIENCE1 = [("20", "2025"), ("3", "2025"), ("92", "2025")]       # route order
PROFILE_S1_BUILDING_M = {"92": 97, "3": 137, "20": 182}         # profile, Oct 25
CEMETERY = [("109", "2024"), ("108", "2024"), ("112", "2024"),  # route order
            ("111", "2024"), ("110", "2024")]
OLD_CEMETERY = ("96", "2025")   # only if the team means Old Storrs Cemetery
DEPOT_GROUPS = 6


def haversine(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_MEAN * math.asin(math.sqrt(a))


def vincenty(lat1, lon1, lat2, lon2):
    """Inverse Vincenty formula on the WGS84 ellipsoid, in m."""
    a, f = 6378137.0, 1 / 298.257223563
    b = a * (1 - f)
    L = math.radians(lon2 - lon1)
    U1 = math.atan((1 - f) * math.tan(math.radians(lat1)))
    U2 = math.atan((1 - f) * math.tan(math.radians(lat2)))
    sU1, cU1, sU2, cU2 = math.sin(U1), math.cos(U1), math.sin(U2), math.cos(U2)
    lam = L
    for _ in range(200):
        sl, cl = math.sin(lam), math.cos(lam)
        ss = math.sqrt((cU2 * sl) ** 2 + (cU1 * sU2 - sU1 * cU2 * cl) ** 2)
        if ss == 0:
            return 0.0
        cs = sU1 * sU2 + cU1 * cU2 * cl
        sig = math.atan2(ss, cs)
        sa = cU1 * cU2 * sl / ss
        c2a = 1 - sa ** 2
        c2m = cs - 2 * sU1 * sU2 / c2a if c2a else 0.0
        C = f / 16 * c2a * (4 + f * (4 - 3 * c2a))
        prev = lam
        lam = L + (1 - C) * f * sa * (sig + C * ss * (c2m + C * cs * (-1 + 2 * c2m ** 2)))
        if abs(lam - prev) < 1e-12:
            break
    u2 = c2a * (a * a - b * b) / (b * b)
    A = 1 + u2 / 16384 * (4096 + u2 * (-768 + u2 * (320 - 175 * u2)))
    B = u2 / 1024 * (256 + u2 * (-128 + u2 * (74 - 47 * u2)))
    ds = B * ss * (c2m + B / 4 * (cs * (-1 + 2 * c2m ** 2)
                                  - B / 6 * c2m * (-3 + 4 * ss ** 2) * (-3 + 4 * c2m ** 2)))
    return b * A * (sig - ds)


def rnd(x):
    """Round half up to a whole metre."""
    return int(math.floor(x + 0.5))


def dist(p, q):
    return haversine(p["lat"], p["lon"], q["lat"], q["lon"])


def name(b):
    return f"{b['box_name_on_Sila_map']} ({b['year_added']})"


def load():
    with open(BOXES, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    with open(SYMBOLS, newline="", encoding="utf-8") as fh:
        syms = list(csv.DictReader(fh))
    for r in rows + syms:
        r["lat"], r["lon"] = float(r["lat"]), float(r["lon"])
    return rows, syms


def find(current, num, year):
    hits = [b for b in current if b["box_name_on_Sila_map"] == num and b["year_added"] == year]
    if len(hits) != 1:
        sys.exit(f"box {num} ({year}): expected 1 current row, found {len(hits)}")
    return hits[0]


def band_of(box, d):
    if box["area"] != "ITS map area":
        return NO_DATA
    if d < BAND_EDGES[0]:
        return BANDS[0]
    if d < BAND_EDGES[1]:
        return BANDS[1]
    return BANDS[2]


def kmeans(points, k, iters=100):
    """Plain k-means on (x, y) in m. Starts: the point nearest the middle, then
    each next start is the point farthest from the starts chosen so far."""
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    starts = [min(points, key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2)]
    while len(starts) < k:
        starts.append(max(points, key=lambda p: min((p[0] - s[0]) ** 2 + (p[1] - s[1]) ** 2
                                                    for s in starts)))
    centers = [(s[0], s[1]) for s in starts]
    groups = []
    for _ in range(iters):
        groups = [[] for _ in range(k)]
        for p in points:
            j = min(range(k), key=lambda i: (p[0] - centers[i][0]) ** 2 + (p[1] - centers[i][1]) ** 2)
            groups[j].append(p)
        new = [(sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)) if g else centers[i]
               for i, g in enumerate(groups)]
        if new == centers:
            break
        centers = new
    return centers, groups


def depot_sample(current):
    depot = [b for b in current if b["area"] == "Depot campus area"]
    lat0 = sum(b["lat"] for b in depot) / len(depot)
    lon0 = sum(b["lon"] for b in depot) / len(depot)
    kx, ky = 111320.0 * math.cos(math.radians(lat0)), 110574.0  # m per degree
    pts = [((b["lon"] - lon0) * kx, (b["lat"] - lat0) * ky, b) for b in depot]
    centers, groups = kmeans(pts, DEPOT_GROUPS)
    out = []
    for c, g in zip(centers, groups):
        pick = min(g, key=lambda p: (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2)[2]
        reach = max(math.hypot(p[0] - c[0], p[1] - c[1]) for p in g)
        out.append((pick, [p[2] for p in g], reach))
    return depot, out


def main():
    ap = argparse.ArgumentParser(description="Nearest mapped outdoor AP for each current box.")
    ap.add_argument("--out", default=str(HERE / "coverage_by_box.csv"))
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args()

    rows, syms = load()
    current = [r for r in rows if r["status"] == "current"]
    print(f"Rows {len(rows)}, current {len(current)}, symbols {len(syms)} "
          f"({sum(s['symbol_type'] == 'star' for s in syms)} stars, "
          f"{sum(s['symbol_type'] != 'star' for s in syms)} arrow shapes)")

    s1 = [find(current, n, y) for n, y in SCIENCE1]
    cem = [find(current, n, y) for n, y in CEMETERY]
    b96 = find(current, *OLD_CEMETERY)
    depot, sample = depot_sample(current)
    focus = {id(b): "Science 1" for b in s1}
    focus.update({id(b): "cemetery (New Storrs, probable)" for b in cem})
    focus[id(b96)] = "cemetery (Old Storrs, only if meant)"
    for pick, _, _ in sample:
        focus[id(pick)] = "Depot sample"

    out_rows, gap_its, gap_all = [], 0.0, 0.0
    for b in current:
        ds = sorted(((haversine(b["lat"], b["lon"], s["lat"], s["lon"]), s) for s in syms),
                    key=lambda t: t[0])
        (d, s), (d2, s2) = ds[0], ds[1]
        g = abs(vincenty(b["lat"], b["lon"], s["lat"], s["lon"]) - d)
        gap_all = max(gap_all, g)
        if b["area"] == "ITS map area":
            gap_its = max(gap_its, g)
        old = b["nearest_marked_AP_m"]
        out_rows.append({
            "box": b["box_name_on_Sila_map"],
            "year_added": b["year_added"],
            "lat": f"{b['lat']:.6f}",
            "lon": f"{b['lon']:.6f}",
            "area": b["area"],
            "nearest_mapped_AP_symbol": s["symbol_no"],
            "nearest_mapped_AP_type": s["symbol_type"],
            "nearest_mapped_AP_next_to": s["next_to_on_ITS_map"],
            "nearest_mapped_AP_m": rnd(d),
            "second_nearest_AP_symbol": s2["symbol_no"],
            "second_nearest_AP_m": rnd(d2),
            "oct21_nearest_marked_AP_m": old,
            "difference_m": "" if old == "" else str(rnd(d) - int(old)),
            "band": band_of(b, d),
            "focus_site": focus.get(id(b), ""),
        })

    print(f"Haversine vs WGS84 ellipsoid, largest gap: {gap_its:.2f} m inside the ITS map area, "
          f"{gap_all:.2f} m over all boxes")
    diffs = [int(r["difference_m"]) for r in out_rows if r["difference_m"] != ""]
    print(f"Oct 21 values: {len(diffs)}; same: {diffs.count(0)}; within 1 m: "
          f"{sum(abs(x) <= 1 for x in diffs)}; within 3 m: {sum(abs(x) <= 3 for x in diffs)}; "
          f"mean difference {sum(diffs) / len(diffs):+.2f} m")
    for r in out_rows:
        if r["difference_m"] not in ("", "0", "1", "-1"):
            print(f"  box {r['box']} ({r['year_added']}): now {r['nearest_mapped_AP_m']} m, "
                  f"Oct 21 {r['oct21_nearest_marked_AP_m']} m")

    print("\nBands:")
    for band in BANDS + (NO_DATA,):
        m = sorted((r for r in out_rows if r["band"] == band), key=lambda r: r["nearest_mapped_AP_m"])
        print(f"  {band}: {len(m)} boxes")
        print("    " + ", ".join(f"{r['box']} ({r['year_added']}) {r['nearest_mapped_AP_m']}" for r in m))
    its = sorted(r["nearest_mapped_AP_m"] for r in out_rows if r["area"] == "ITS map area")
    n = len(its)
    print(f"  ITS map area: {n} boxes, median {(its[(n - 1) // 2] + its[n // 2]) / 2} m")
    for e in BAND_EDGES:
        print(f"  boxes within 10 m of the {e} m edge: {[x for x in its if abs(x - e) <= 10]}")

    print("\nScience 1 boxes (2025):")
    for p, q in itertools.combinations(s1, 2):
        sep = dist(p, q)
        gap = abs(PROFILE_S1_BUILDING_M[p["box_name_on_Sila_map"]] - PROFILE_S1_BUILDING_M[q["box_name_on_Sila_map"]])
        print(f"  {name(p)} to {name(q)}: {sep:.1f} m apart; profile building distances differ by {gap} m "
              f"({'fits' if gap <= sep else 'does not fit'})")
    for b in s1:
        ds = sorted((haversine(b["lat"], b["lon"], s["lat"], s["lon"]), s["symbol_no"], s["next_to_on_ITS_map"])
                    for s in syms)[:2]
        print(f"  {name(b)}: " + "; ".join(f"symbol {k} {where} {d:.1f} m" for d, k, where in ds))

    print(f"\nDepot campus area: {len(depot)} current boxes; nearest mapped AP to any of them "
          f"{min(r['nearest_mapped_AP_m'] for r in out_rows if r['area'] == 'Depot campus area')} m")
    for pick, members, reach in sample:
        print(f"  pick {name(pick)} for {len(members)} boxes within {reach:.0f} m of their middle: "
              + ", ".join(name(b) for b in sorted(members, key=lambda b: b["lon"])))

    # Route: Science 1, cemetery, (box 96), then the Depot picks in the order with
    # the shortest straight line total from the last cemetery stop.
    last = cem[-1]
    picks = [p for p, _, _ in sample]
    order = min(itertools.permutations(picks),
                key=lambda o: dist(last, o[0]) + sum(dist(a, c) for a, c in zip(o, o[1:])))
    print("\nRoute, straight line between stops:")
    prev = None
    for b in s1 + cem:
        print(f"  {name(b)} {b['lat']:.6f},{b['lon']:.6f}  {'' if prev is None else f'{rnd(dist(prev, b))} m'}")
        prev = b
    print(f"  (if meant) {name(b96)} {b96['lat']:.6f},{b96['lon']:.6f}  {rnd(dist(last, b96))} m from {name(last)}")
    print(f"  first Depot stop {name(order[0])}: {rnd(dist(last, order[0]))} m from {name(last)}, "
          f"{rnd(dist(b96, order[0]))} m from {name(b96)}")
    prev = None
    for b in order:
        print(f"  {name(b)} {b['lat']:.6f},{b['lon']:.6f}  {'' if prev is None else f'{rnd(dist(prev, b))} m'}")
        prev = b

    if not args.no_write:
        with open(args.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(out_rows[0]))
            w.writeheader()
            w.writerows(out_rows)
        print(f"\nWrote {len(out_rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
