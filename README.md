# Heart Alphionanda

My portfolio: a small game that walks through 2023 to 2026, and a CV in the same world.

| Path | What it is |
|---|---|
| [`index.html`](index.html), [`game/`](game) | The game. Four chapters, one battle per project, plain JavaScript and three.js |
| [`cv.html`](cv.html) | The CV, with a small working system beside each project |
| [`projects/simpang-mentawai`](projects/simpang-mentawai) | Detect-and-avoid software for a small medical drone: C code written the DO-178C way, tests, proofs, 50,000 simulated crossings with recorded Indonesian flights, and a 3D site where you fly the crossing yourself |
| [`projects/sayap-labuan-bajo`](projects/sayap-labuan-bajo) | A simulated loads and structures study of an N219-class amphibian against Part 23: Python code, compliance matrix, report, and an aircraft you take apart, fix and fly |
| [`projects/jatuh-sampit`](projects/jatuh-sampit) | Two rocket stages that fell on Indonesia: 1,000 simulated futures each, a neural network tested on December 2026 re-entries, and a 3D story where you have the watch |
| [`projects/nadi-denpasar`](projects/nadi-denpasar) | What a check-in outage would do to Bali's airport: a walkable 3D world, a queue model set from the September 2025 attack in Europe, and the analysis |
| [`projects/langit-jakarta`](projects/langit-jakarta) | GPS quality over Jakarta in 2026, from real flight data: 3D replay, ride along, a small controller game and the analysis |
| [`projects/mata-natuna`](projects/mata-natuna) | Satellite constellation study for vessels without AIS in the North Natuna Sea: Python model, tests and a 3D site |

## Run it

There is no build step.

```bash
python -m http.server 8000     # then open http://localhost:8000
```

Walk with the arrow keys or WASD and press E to interact. On a phone, drag anywhere and tap the button.

## Credits

The game's characters, art and music are original. Fonts are [Jersey 20](https://github.com/scfried/soft-type-jersey) and [Geist](https://github.com/vercel/geist-font), both under the SIL Open Font License. [three.js](https://threejs.org) r170 is included in `assets/` under the MIT licence.

Licences: see each project folder. The Mata Natuna vessel data is CC BY-NC 4.0. The Langit Jakarta flight data is derived from adsb.lol under the Open Database License 1.0, and so is Nadi Denpasar's. Its people and surfaces come from MakeHuman, Poly Haven and the CMU motion capture database; its README has the credits. Jatuh Sampit uses orbit data shared through Fallen (CC BY 4.0) and NASA imagery; see its README. Simpang Mentawai's flight tracks are derived from adsb.lol under the Open Database License 1.0; its LICENSE lists the rest.
