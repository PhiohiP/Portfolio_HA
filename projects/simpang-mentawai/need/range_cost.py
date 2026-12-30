"""Does the flight close, and what would it cost next to a boat? Every input is
printed or written here, so that a reader can change it. [S] has a source in
docs/ALTERNATIVES.md or docs/OPERATION.md, [A] is assumed."""
AC = {'Wingcopter 198': (94, 90), 'Gadfin Spirit One': (250, 100)}      # [S] published range km, speed km/h; the makers do not say with what load or wind
ROUTE = {'Tuapejat - Sioban': 24, 'Tuapejat - Muara Siberut': 63, 'Tuapejat - Saumanganyak': 80, 'Tuapejat - Sikakap': 108}
RES, P0, PS = .20, 1560, 135                                            # [A] reserve; [S] cruise power W, from 2 x 814 Wh over 94 km at 90 km/h, used for both; [S] three radars W
print('usable range, km = published x (1 - 20 % reserve) x sensor power x headwind'); print('aircraft | still air | 5 m/s headwind | 10 m/s headwind')
for n, (r, v) in AC.items():
    for more, t in ((1, ''), (1.5, ', cruise power 50 % above that of the published range')):
        u = [r * (1 - RES) * P0 / (P0 * more + PS) * (1 - w * 3.6 / v) for w in (0, 5, 10)]; print(n + t, '|', ' | '.join(f'{x:.0f}' for x in u))
        for k, d in ROUTE.items(): print('   ', k, d, 'km: ', f'closes up to a headwind of {(1 - d / u[0]) * v / 3.6:.0f} m/s' if d < u[0] else 'does not close in still air')
# --- cost. One flight is out and back, 1.4 to 2.3 hours in the air for 63 to 108 km each way.
FX = 18400                                                              # [S] rupiah per dollar, December 2026
RUN = {'two remote pilots': (12e3, 36e3), 'maintenance, 10 to 15 % of the aircraft price': (15e3, 45e3), 'insurance, 5 to 8 % of the aircraft price': (7.5e3, 24e3), 'energy, permits, data link, travel': (5.5e3, 15e3)}      # [A] dollars a year
low, high = (sum(x[i] for x in RUN.values()) for i in (0, 1)); fixed = [((2 * ac + 2 * 60e3) / 5, r) for ac, r in ((75e3, low), (150e3, high))]
print('\nyearly running cost, US dollars, all assumed:'); [print('   ', k, f'{a:,.0f} to {b:,.0f}') for k, (a, b) in RUN.items()]; print(f'    total {low:,.0f} to {high:,.0f}')
print('\ncost per flight out and back, US dollars: two aircraft (75,000 to 150,000 each) and two sensor sets (60,000 each) over five years, plus running cost')
for N in (250, 750, 1500): print(f'    {N} flights a year: {sum(fixed[0])/N:,.0f} to {sum(fixed[1])/N:,.0f}, of which sensors {2*60e3/5/N:,.0f}')
H2 = [2 * d / 92.6 * (P0 + PS) / 1000 / 16.5 * c for d, c in ((63, 20), (108, 100))]      # [A] fuel cell gives 16.5 kWh a kg (half of the heating value); hydrogen in bottles 20 to 100 dollars a kg, brought by boat
print(f'hydrogen, not included above: {H2[0]:.0f} to {H2[1]:.0f} US dollars a flight, all assumed')
print('\nchartered long boat with three 40 hp engines, out and back; flights a year at which the drone costs the same, cheap drone and dear boat to dear drone and cheap boat (hydrogen included)')
print('route | litres | US dollars with crew | break-even with sensors | without')
for k, d in (('Tuapejat - Muara Siberut', 63), ('Tuapejat - Saumanganyak', 80), ('Tuapejat - Sikakap', 108)):
    L = [3 * q * h * d / 108 for q, h in ((12, 7), (18, 9))]; B = [(L[0] * 10e3 + 6e5) / FX, (L[1] * 15e3 + 1e6) / FX]      # three 40 hp engines [S]; 12 to 18 litres an hour each [A]; 7 to 9 hours for 216 km [A], less for shorter routes; Rp 10,000 to 15,000 a litre on the islands [A]; crew Rp 600,000 to 1,000,000 [A]
    h = [2 * d / 92.6 * (P0 + PS) / 1000 / 16.5 * c for c in (20, 100)]; be = lambda x: f'{(sum(fixed[0]) - x) / (B[1] - h[0]):,.0f} to ' + (f'{(sum(fixed[1]) - x) / (B[0] - h[1]):,.0f}' if B[0] > h[1] else 'never')
    print(f'{k}, {d} km | {L[0]:.0f} to {L[1]:.0f} | {B[0]:.0f} to {B[1]:.0f} | {be(0)} | {be(24e3)}')
