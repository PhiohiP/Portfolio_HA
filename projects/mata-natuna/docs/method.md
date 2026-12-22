# Method

## The metric

A vessel is **located** when the newest fix that has reached the operator is at most 3 hours old. The score is the average share located over 13 days, after a 2-day warm-up, for 1,152 simulated vessels (24 fleets of 48). All designs face the same vessels, wind and luck.

For a real fleet of 48, the share at one instant swings widely around the 78% average: 65% to 90% in 95% of samples.

## Orbits (`orbit.py`)

Circular orbits at 550 km with secular J2 drift, WGS84 ground points. A pass is timed at the moment the vessel is level with the satellite. Error against SGP4 grows linearly and reaches about 58 km after 10 days at 10°. The runs last 15 days, so expect about 85 km by their end. This shifts individual passes by seconds and barely changes the averages.

## Radar (`radar.py`)

1. **Sea clutter:** wind-direction-averaged B0 term of XMOD2 (Li and Lehner 2014, X band, VV, valid 20–45° and 2–20 m/s). CMOD5 for the C-band calibration.
2. **Noise:** the ICEYE product guide gives about −21 to −22 dB at 21–29°. Moving the beam to 30–45° costs 3 to 4 dB, from slant range cubed times the sine of incidence.
3. **Hull echo:** `0.08 L^(7/3) (0.78 + 0.11 θ)` in m² (Vachon et al., in the FFI review), shifted by an offset and spread fitted below.
4. **Threshold:** one false alarm per 10 million pixels in K-distributed clutter with order 4 (assumed). For single-look images that is about 15 dB above the mean.
5. **Detection:** a fluctuating target spread over its pixels, averaged over boat-to-boat differences.

**Calibration.** Offset and spread are fitted so that a model of Sentinel-1 VH reproduces the rates in Paolo et al. (2024): about 60% at 15–20 m, over 70% at 25 m, about 80% at 25–50 m and over 95% above 50 m. The fit gives −4.3 dB and 9.6 dB. The VH ratios, Sentinel-1 noise floor and 7 m/s wind used in the fit are assumed.

**Cross-check, not fitted.** RADARSAT-2 detected about 20% of 20 m vessels and 90% of 60 m vessels (Kroodsma et al. 2022). The model gives about 16% and 55%, so it is close for small boats and pessimistic for large ones.

**Wooden hulls.** RADARSAT-2 measured a VV signal-to-clutter ratio of only 5–9 dB for 16 m wooden boats (Remote Sensing 11, 2938). `radar.WOOD` is a rough case for this. With it, the chosen mode detects about 1 in 10 of the 18 m boats.

**Why the mode changed.** The first design used a 100 km class scan at 21–29° with 15 m pixels. Steep views make the sea bright, and a small boat drowns in a 15 m pixel.

| Mode | Swath | Pixel | 18 m boat, all winds |
|---|---|---|---|
| Wide scan, 21–29° | 84 km | 15 m | 13% |
| Steep strip, 20–30° | 30 km | 3 m | 42% |
| Shallow strip, 30–45° | 30 km | 3 m | 71% |
| **Two-beam strip, 30–45°** | **60 km** | **6 m** | **60%** |

The two-beam strip finds the most boats per pass. The 3.4 × 0.74 m antenna can fly it: the ambiguity limit is 1.6 m² against 2.5 m² of antenna, each beam covers about 32 km, and azimuth resolution is about 5 m.

## Radio (`radio.py`)

Three satellites 150 km apart, 300 ns error per time difference (both assumed), vessel on the sea surface. The 95% ellipse has a 1–2 km semi-axis below the satellite, 6 km at 60° and 9 km at 65°. Views beyond 65° are discarded in the base case. That scale agrees with the few hundred metres to few kilometres reported for commercial clusters.

## Data delay (`ground.py`)

Stations at Rumpin, Parepare, Kototabang and Biak (approximate positions, 5° minimum elevation) see the satellites while they are still near the study area, so waiting time is close to zero. With a 150 Mbit/s link and 20 minutes of processing (both assumed) a fix takes about 21 minutes. The base case uses 30.

## Assumptions and their range

| Assumption | Weak | Base | Strong | Basis |
|---|---|---|---|---|
| Vessels that transmit | 50% | 80% | 95% | assumed |
| Radio detection per pass | 50% | 70% | 90% | assumed; some vessels are always easier to hear |
| Farthest radio angle | 55° | 65° | 70° | `radio.py` |
| Data delay | 90 min | 30 min | 15 min | `ground.py` |
| Hull echo | −6 dB | fitted | +4 dB | `radar.py` |
| Wind | × 1.3 | 3–11 m/s | × 0.8 | assumed around monsoon conditions |

## Cost (`cost.py`)

Radar satellite $30M, radio cluster $15M, launch $30M per plane, 15% for development, insurance and spares, 25% for operations. The launch price is TeLEOS-1 in 2015, which flew to 15°. Reaching 10° from Sriharikota needs about 490 m/s of plane change if done in one burn. One launch could serve both planes instead: with a 100 km altitude offset they drift 180° apart in about 500 days.

## Buying instead (`market.py`)

The 43 ICEYE satellites in the orbit file, propagated with SGP4, at the August 2025 list price of $1,150 per 30 × 50 km strip. Bulk discounts, which are likely, are not included; the site lets you change the price.

## Sources

- Paolo et al. 2024, Nature. https://pmc.ncbi.nlm.nih.gov/articles/PMC10764273
- Kroodsma et al. 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC9722684
- Li and Lehner 2014, XMOD2. https://elib.dlr.de/86135/1/TGRS-2012-00997-proof-reading.pdf
- FFI review of vessel detection. https://kudos.dfo.no/dokument/53522863-a248-47a0-bca0-dd0c5aa97f8c/filer/2ebd3989-55a9-47c9-aca7-2bfe33c8e764.pdf
- ICEYE product guide V4. https://earth.esa.int/eogateway/documents/20142/37627/ICEYE-SAR-Product-Guide-V4.pdf
- Small wooden boats in RADARSAT-2. https://mdpi-res.com/d_attachment/remotesensing/remotesensing-11-02938/article_deploy/remotesensing-11-02938.pdf
- SkyFi price list, August 2025. https://skyfi.com/files/SkyFi_Pricing_August_2025.pdf
- Lawal and Radice 2013. https://www.slideshare.net/slideshow/near-equatorial-orbit-small-sar-constellation-for-developing-nations/37627220
