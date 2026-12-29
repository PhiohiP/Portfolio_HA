# About this project

I am Heart Alphionanda, an Aerospace Engineering student at Institut Teknologi Bandung, graduating in 2027. I am looking for work in aircraft loads, structures or certification. [CV and portfolio](https://heart-alphionanda.vercel.app/cv.html), [LinkedIn](https://www.linkedin.com/in/heart-alphionanda-72053b24a), [GitHub](https://github.com/PhiohiP).

This is a simulated loads and structures study of a 19-seat amphibian in the class of the N219, checked paragraph by paragraph against Part 23, the rule for small aircraft. The page you are on lets you see the results on the aircraft and fly them.

[facts]

## What came out

- **Gusts size the wing, and altitude matters.** The rule keeps the full gust to 20,000 ft. An earlier version stopped at 12,000 ft, and that wing would have failed.
- **Four float compartments are not enough.** They meet the minimum number in the rule, but the aircraft capsizes with any two flooded. Ten with some foam stay upright, with the assumed hull lines.
- **Flutter depends on aileron balance.** With full mass balance the wing is clear past the required speed. At 75% balance and a disconnected control it is not, and a hinge stiffness between 10 and 25 Hz is bad even with full balance.
- **A shell model agrees.** The wing box was solved again in MYSTRAN from a Nastran deck: tip deflection within 2%, skin stress 3 to 8% lower than the beam formula.

## What it is not

It is not a certification. Of 108 rule entries that apply, 21 have a result, 32 have loads but no full strength check, and 43 are still open. Nothing here has been tested, and no engineer or authority has reviewed it.

- **The tailplane root fails as modelled**, with a margin of -0.52. Plates of 2.4 mm instead of 1.4 would hold (+0.54).
- **The wing margin is modest.** It is 0.15, or 0.14 if the panel ends give no support, and about 4% of the samples in the uncertainty study fail.
- **Two plausible variations fail:** a softer outer wing and a fuller float bow.

The 3D fuselage, cabin and systems are drawn by eye; wing, tail and floats follow the study.

## Four mistakes this study made

- **The gust stopped too low.** The first issue checked gusts to 12,000 ft. The rule goes to 20,000. Bending went up and the wing had to be resized.
- **A strength value that proved nothing.** The wing was sized to an assumed 280 MPa and then checked against the same number. The value now comes from a calculated panel, which showed that 280 was too high for the thin outer wing.
- **A margin that was too good.** One factor for stringer twist was used where it did not apply. The wing margin was quoted as 0.19; done properly it was 0.07. The stringers were redesigned to get back to 0.15.
- **Flutter that was not there.** At some mode counts the solver reported instabilities. The cause was a frequency grid that was too coarse, not the aircraft. With a finer grid the answer stopped moving.

## How it was made

I chose the problem, set the scope and made the design decisions. The code, the 3D model and the drafts were written with Claude, an AI assistant, under my direction. My decisions include:

- keeping the rule's minimum design speeds instead of the lower speeds published for the N219
- replacing assumptions with published data before computing, wherever a source could be found
- accepting 80 kg less payload for floats that survive any two flooded compartments
- thickening the wing plates for fatigue life
- having the study attacked by three AI reviewers and correcting what they found

## Try it in three minutes

1. **Loads** shows where the first wing fails. It is thinner than the study's wing on purpose, so that you can see the failure.
2. **Water** floods two compartments of the right float.
3. Tap the score at the top right to see all five checks. **Design** lets you fix the four that fail, or press **Study result**. Then press **Fly**.

## Contact

[alphionandaheart@gmail.com](mailto:alphionandaheart@gmail.com), [CV and portfolio](https://heart-alphionanda.vercel.app/cv.html), [LinkedIn](https://www.linkedin.com/in/heart-alphionanda-72053b24a), [GitHub](https://github.com/PhiohiP). The code, the calculations and the CAD file are in the [project repository](https://github.com/PhiohiP/Portfolio_HA/tree/main/projects/sayap-labuan-bajo).
