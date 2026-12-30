"""Wave height near Mentawai from ERA5 (public ARCO-ERA5 archive), at 07:00 and
13:00 local time, and hourly wind and rain from the Open-Meteo archive (ERA5).
Writes one row per day. Usage: fetch_weather.py OUT.csv 2023-10-01 2026-09-30"""
import sys, json, datetime as dt, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
from numcodecs import Blosc
B = 'https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/significant_height_of_combined_wind_waves_and_swell/'
POINTS = {'mentawai_strait': (-1.75, 99.75), 'sipora_strait': (-2.5, 99.75), 'ocean_side': (-2.5, 99.25)}
def get(u):
    for k in range(5):
        try: return urllib.request.urlopen(u, timeout=60).read()
        except Exception as e: err = e
    raise err
def wave(t):
    h = int((t - dt.datetime(1900, 1, 1)).total_seconds() // 3600); a = np.frombuffer(Blosc().decode(get(f'{B}{h}.0.0')), '<f4').reshape(721, 1440)
    return [float(a[round((90 - la) * 4), round(lo * 4)]) for la, lo in POINTS.values()]
a, b = map(dt.date.fromisoformat, sys.argv[2:4]); days = [a + dt.timedelta(i) for i in range((b - a).days + 1)]
W = json.loads(get(f'https://archive-api.open-meteo.com/v1/archive?latitude=-2.4&longitude=99.8&start_date={a}&end_date={b}&hourly=wind_speed_10m,wind_speed_100m,wind_gusts_10m,precipitation&wind_speed_unit=ms&timezone=Asia%2FJakarta'))['hourly']
with ThreadPoolExecutor(8) as ex: V = list(ex.map(wave, [dt.datetime(d.year, d.month, d.day, h) for d in days for h in (0, 6)]))
with open(sys.argv[1], 'w') as f:
    f.write('date,' + ','.join(f'swh07_{p},swh13_{p}' for p in POINTS) + ',' + ','.join(f'{k}{h:02d}' for k in ('wind10_', 'wind100_', 'gust10_', 'rain_') for h in range(6, 18)) + '\n')
    for i, d in enumerate(days):
        s = slice(24 * i + 6, 24 * i + 18); f.write(f"{d}," + ','.join(f'{V[2*i][p]:.2f},{V[2*i+1][p]:.2f}' for p in range(len(POINTS))) + ',' + ','.join(f'{x:.1f}' for k in ('wind_speed_10m', 'wind_speed_100m', 'wind_gusts_10m', 'precipitation') for x in W[k][s]) + '\n')
