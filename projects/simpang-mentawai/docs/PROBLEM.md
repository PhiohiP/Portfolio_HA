# The problem

## In one paragraph
The Mentawai Islands depend on boats. High swell can stop small boats there while the wind is light enough for a drone. Indonesian rules allow a long drone flight only if the drone can detect and avoid other aircraft, and they do not say how good it must be. This project builds that function and measures it on recorded Indonesian traffic. How many days boats really stop, and how many medical deliveries wait, is **not known** from public sources.

## How often is the sea too high?
Three years, October 2023 to September 2026, hour by hour from 06:00 to 18:00 (`need/weather.py`, `results/weather.txt`). Three wave models are used because they do not agree. "Lost day" means the same for both sides: not enough good hours in a row (three for the boat, two for the drone).

| Place | BMKG limit passed in some hour, days a year | Lost day for the boat by that limit | Waves above 1.25 m in some hour, any wind | Lost day for the boat by waves alone | Drone can fly in the hours above the BMKG limit | and in the hours with waves above 1.25 m |
|---|---|---|---|---|---|---|
| Mentawai Strait, toward Padang | 3 to 13 | 0 to 2 | 6 to 50 | 1 to 26 | 44 to 49 % | 75 to 89 % |
| Between Sipora and Pagai | 11 to 30 | 1 to 2 | 34 to 343 | 16 to 328 | 49 to 58 % | 88 to 96 % |
| Ocean side | 29 to 30 | 2 | 315 to 355 | 299 to 344 | 58 to 59 % | 96 % |

**The BMKG limit** is the weather agency's warning for small boats: waves of 1.25 m **and** wind of 15 kt (https://jogja.antaranews.com/berita/852708/bmkg-nelayan-dan-kapal-penyeberangan-waspadai-risiko-pelayaran).

- **By the BMKG limit the case for a drone is weak.** It is passed on 11 to 30 days a year between Sipora and Pagai, mostly for a few hours. Only 1 or 2 days a year are lost for the boat, and in the bad hours the drone can fly only about half of the time.
- **By waves alone it could be strong, but the models do not agree:** 16 to 328 lost days a year at the same place. The strait is narrow and the models see its shelter differently. No wave measurement from the strait was found that could decide.
- **Part of the disagreement is the grid.** Near the islands each model answers for a different piece of sea. ERA5-Ocean has cells of about 55 km. The one used for the strait lies 28 km east of it, on the sheltered side, and gives a mean of 0.88 m at 07:00. The finer copy of the same ERA5 data, used in an earlier version, gives 1.25 m in the strait, because it is halfway between that cell and the next one on the ocean side (1.61 m). MFWAM has cells of about 9 km, small enough for the strait, and gives 1.68 m. So the high end is more likely than ERA5-Ocean suggests, but no model is proved right here. ECMWF WAM covers 943 of the 1,096 days.
- **Waves without wind do matter.** On 14 July 2025 a boat with 18 people overturned there in high waves. The models give 1.4 to 2.2 m and 13 kt, below the BMKG wind limit. The high waves here are swell from far away, and in those hours the drone could fly 88 to 96 % of the time.
- **What can be said:** the drone's own weather is good (96 % of the daylight hours, within 10 m/s at 100 m, gusts of 15 m/s and rain of 2.5 mm/h). How often it can go when the boat cannot is somewhere between almost never and most of the year. The port authority can stop departures. A count of those days, or boat logs from Tuapejat, would settle it better than any model. That is the second letter in `docs/QUESTIONS.md`.
- An earlier version of this file said "26 to 174 days" and compared the worst hour for the boat with the best two hours for the drone. That was unfair to the boat.
- Thunderstorms smaller than the grid are missed, so the drone share is too kind.

## What the news says
- The fast boat between Padang and Tuapejat had been cancelled 13 times for weather when it was cancelled again on 22 September 2026. The report gives no start date for the count (https://amakomedia.com/metro/imbas-cuaca-ekstrem-mentawai-fast-sudah-13-kali-batal-ke-tuapejat/). It was cancelled again on 28 December 2026 (https://padangkita.com/polda-sumbar-perketat-pengamanan-mv-mentawai-fast-batal-berangkat-akibat-cuaca-buruk/).
- On 14 July 2025 a boat with 18 people, a wooden long boat with three 40 hp engines on the way from Sikakap to Tuapejat, overturned in the strait between Sipora and Pagai in high waves (https://www.kompas.id/artikel/kapal-terbalik-di-mentawai-bmkg-ingatkan-potensi-cuaca-buruk-di-pesisir-dan-perairan-sumbar).
- In 2015 the head of the health office said that the referral boat went twice a week, took over 14 hours to Padang, and waited out storms (https://www.liputan6.com/health/read/2363823). That is about patients, and it is old.

## Medicine: two statements that do not agree
- 15 July 2026, head of the district pharmacy store: stock is 100 % available, and is sent to all 15 health centres (https://www.sa-nusantara.com/2026/07/ketersediaan-obat-kepulauan-mentawai-aman-instalasi-farmasi.html).
- 21 July 2026, head of the district health office: stock still has to be added, and distribution to all islands strengthened (https://www.faktahukumnasional.com/2026/07/kadis-kesehatan-mentawai-stok-obat.html).

Neither mentions boats or weather. So the need for a **medicine** drone is not shown. Routine medicine is better solved by more stock. What stock cannot solve is blood, laboratory samples and rare urgent items. No public number was found for those.

## Size of the demand, a guess
15 health centres today. A district regulation of 2015 names 12 and where they are (https://peraturan.bpk.go.id/Download/259512/Perbup%20No%2030%20Tahun%202015.pdf): three on Sipora, the island of the hospital (Mapaddegat, Sioban, Bosua), and nine on Siberut and the Pagai islands. The places of the three newer ones were not found, so **9 to 12 centres** are across the water. An earlier version said 14, which was wrong. If each of them sends samples or needs an urgent item once every one to two weeks, that is about 230 to 620 flights a year. This is an assumption, made only to see what a flight would cost (`docs/ALTERNATIVES.md`).

## Who
All assumed, nobody has been asked: used by the district health office and the hospital at Tuapejat, paid by the district or the Ministry of Health, flown by a licensed drone company. `docs/QUESTIONS.md` is a one-page list ready to send to the health office. **Its answers matter more than any further work on this side.**

## Drone delivery in Indonesia today
- **Bali, 2026.** A press release calls it the first food delivery beyond visual line of sight in Indonesia: flown by SKYY Network with Grab and A2Z aircraft, in controlled airspace near Ngurah Rai airport, with a DGCA certificate and a risk assessment by the SORA method, "now operational" as a proof of concept (https://www.suasnews.com/2026/10/a2z-drone-delivery-chosen-as-technology-partner-for-indonesia-drone-delivery-trials/). It does not say how the drone detects and avoids aircraft.
- **South Sulawesi, 2019.** A pilot of the planning ministry with medicine.

So a service can be approved without what this project builds, at least on a short route. The case for this project is narrower: the rule asks for the function (PM 37/2020, attachment, 3.3.2 a), does not say how good it must be, and the one approved service has not said how it complied. A way to **measure** it is missing. An operator and the authority could use one, most of all on long routes where nobody can watch the sky.

## Sources for the basic facts
Population 95,323 (BPS 2026 through statsindo.com, a third-party site). 15 health centres, 5 without beds: decree HK.01.07/MENKES/1206/2026, https://regpus.kemkes.go.id. One public hospital, at Tuapejat.
