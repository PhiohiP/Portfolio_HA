# Method and limits

**Question.** When a shared check-in system fails, how fast do departures fall apart, and which backup helps most?

## Measured: Europe, 20 to 22 September 2025
- Source: adsb.lol daily archives. A departure is an aircraft heard low (under about 900 ft above the field) within 7 km, then above 2,200 ft within 25 km inside seven minutes.
- Each callsign is compared with its own median time on the same weekday in the two weeks before. Passenger aircraft types only. Matches further apart than 8 hours are dropped.
- "Not seen" flights are not all cancellations: 3 to 7% also go missing at Amsterdam and Frankfurt.
- Dublin is left out: Terminal 2 was evacuated on Saturday 20 September.
- Monday 22 September: Amsterdam and Frankfurt were not hit, but Amsterdam left 13 minutes earlier than usual, so shifts of about that size mean nothing.

## Model (`site/model.js`)
- Every flight has its own desks, sized for a normal day (85% full), from one shared hall. Work that needs the system takes `slow` times as long. The share of a flight's work that needs it is drawn evenly between 0 and 1.
- `slow` is fitted to the deciles of the delays, one number per airport and day. Hour-by-hour medians are not used in the fit: correlation 0.72, -0.47 and 0.91 for Brussels (Sat, Sun, Mon), 0.05, 0.00 and 0.49 for Berlin.
- Airports that were not hit fit 1.6 to 2.0, so values up to about 2 cannot be told from ordinary delays.
- An earlier version with one common line for all passengers failed: it gave no delay in the morning, when the real ones were already large.

## Bali
- No open receiver heard any aircraft within 80 km on 20 September 2025 or 19 November 2026.
- Timetable: flights with a known Bali route (vradarserver standing data) on 20 to 22 November 2026, take-off worked back from where they were first heard. The same step on Jakarta departures, whose take-off is heard: 10th to 90th percentile of the error is -7 to -1 minutes.
- 125 flights were traced this way. Hours are smoothed, then scaled to the airport's count for 19 to 21 December 2026 (about 112 international and 105 domestic departures a day). Domestic passengers per flight (129) follow from the same count. Flights to places without receivers are missing from the hours.
- The day on the page is one timetable close to the middle of the 60 redrawn runs in `uncertainty.mjs`. The findings quote those runs.
- Assumed, not measured: strength and start of every backup, share of passengers using a desk (80% international, 60% domestic), queue space.
- Not modelled: late arrivals, crew hours, security, immigration.

## Art sources, checked December 2026

- MakeHuman base mesh, targets, clothes, hair and skins. The project's LICENSE.md puts all bundled assets under CC0 1.0 (since September 2020) and says that exports carry no restriction. The older download mirror still has AGPL headers in the clothes files; the same files are in the CC0 set.
- CMU motion capture, clips 07_01, 08_04, 09_01, 18_08, 18_10, 40_10, 40_11 and 77_02. Free for research and commercial use; the database asks for the acknowledgement given in the README. Hands for phone, laptop, suitcase, offering and greeting are placed by the script `art/clips.py`.
- Poly Haven textures and leaf pictures, CC0.
- One pair of shoes in the clothes set shows a sportswear logo. It is not used, and the logo on the shirts is painted over.
- Speed was only measured on a computer without a graphics card, so frame rates on real laptops and phones are unknown. The page lowers its own detail when frames get slow.
