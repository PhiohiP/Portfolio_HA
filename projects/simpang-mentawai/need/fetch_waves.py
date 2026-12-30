"""Hourly wave height for three points and three wave models, from the Open-Meteo
marine archive: MFWAM (their default), ERA5-Ocean and ECMWF WAM.
Usage: fetch_waves.py OUT.csv 2023-10-01 2026-09-30"""
import sys, json, datetime as dt, urllib.request
MODEL = {'mfwam': '', 'era5': '&models=era5_ocean', 'ecmwf': '&models=ecmwf_wam025'}; P = ('strait', 'sipora', 'ocean'); a, b = sys.argv[2:4]
with open(sys.argv[1], 'w') as f:
    f.write('date,model,' + ','.join(f'{p}{h:02d}' for p in P for h in range(6, 18)) + '\n')
    for m, q in MODEL.items():
        J = json.load(urllib.request.urlopen(f'https://marine-api.open-meteo.com/v1/marine?latitude=-1.75,-2.5,-2.5&longitude=99.75,99.75,99.25&start_date={a}&end_date={b}&hourly=wave_height&timezone=Asia%2FJakarta{q}', timeout=300))
        for i in range((dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days + 1):
            v = [x for j in J for x in j['hourly']['wave_height'][24*i+6:24*i+18]]
            if None not in v: f.write(f"{dt.date.fromisoformat(a) + dt.timedelta(i)},{m}," + ','.join(f'{x:g}' for x in v) + '\n')
