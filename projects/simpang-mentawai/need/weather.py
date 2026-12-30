"""On how many days is the sea too high for a small boat, and could the drone fly
then? Hour by hour, 06:00 to 18:00, with the same kind of test for both: the day
is lost when there are not enough good hours in a row (boat 3, drone 2).
Two limits for the boat, because they give very different answers:
  BMKG  waves above 1.25 m AND wind above 15 kt, the warning for small boats
  waves waves above 1.25 m, whatever the wind (not the BMKG limit)
Drone, chosen for this project: wind up to 10 m/s at 100 m, gusts up to 15 m/s,
rain below 2.5 mm/h. Wind and rain: need/weather.csv (ERA5). Waves: need/waves.csv,
three models, because they do not agree between the islands."""
import csv, os, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); hr = range(6, 18)
R = {r['date']: r for r in csv.DictReader(open(H + '/weather.csv'))}; W = list(csv.DictReader(open(H + '/waves.csv')))
def arr(rows, k): return np.array([[float(r[f'{k}{h:02d}']) for h in hr] for r in rows])
def window(ok, n): return np.lib.stride_tricks.sliding_window_view(ok, n, axis=1).all(2).any(1)
def drone(rows): return (arr(rows, 'wind100_') <= 10) & (arr(rows, 'gust10_') <= 15) & (arr(rows, 'rain_') < 2.5)
f = drone(R.values()); print(f"{len(R)} days, {min(R)} to {max(R)}. The drone could fly in {100*f.mean():.0f} % of the daylight hours, and for two hours in a row on {100*window(f, 2).mean():.1f} % of the days\n")
print('place | wave model | BMKG limit passed in some hour, days a year | no three good hours for the boat, BMKG | waves above 1.25 m in some hour | no three good hours, waves alone | drone can fly in the hours above the BMKG limit | and in the hours with waves above 1.25 m')
for p, n in (('strait', 'Mentawai Strait, toward Padang'), ('sipora', 'between Sipora and Pagai'), ('ocean', 'ocean side')):
    for m, mn in (('mfwam', 'MFWAM'), ('era5', 'ERA5-Ocean'), ('ecmwf', 'ECMWF WAM')):
        w = [r for r in W if r['model'] == m]; a = arr(w, p); r = [R[x['date']] for x in w]; fl = drone(r); hi = a > 1.25; bm = hi & (arr(r, 'wind10_') > 7.72); y = lambda b: f'{365*b.mean():.0f}'
        print(' | '.join([n, mn, y(bm.any(1)), y(~window(~bm, 3)), y(hi.any(1)), y(~window(~hi, 3)), f'{100*fl[bm].mean():.0f} %', f'{100*fl[hi].mean():.0f} %']))
print('\ntwo days from the news: highest wave between Sipora and Pagai in each model, highest wind at 10 m')
for d, t in (('2025-07-14', 'a boat with 18 people overturned between Sikakap and Tuapejat'), ('2026-09-22', 'the fast boat from Padang was cancelled')):
    print(d, t, '|', ', '.join(f"{r['model']} {arr([r], 'sipora').max():.1f} m" for r in W if r['date'] == d), '|', f"{arr([R[d]], 'wind10_').max()/.514444:.0f} kt")
