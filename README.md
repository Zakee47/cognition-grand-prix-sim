<h1 align="center">Cognition Grand Prix Simulator</h1>

<p align="center">
  <b>Put your driver on four public circuits before race day.</b><br>
  <sub>Bundled maps · F1TENTH physics · CPU-rendered onboard camera</sub>
</p>

![An onboard view rendered by the local simulator at Spielberg](docs/readme/overview.jpg)

Run a solo practice lap on the Austrian (Spielberg), British (Silverstone),
Belgian (Spa), or Dutch (Zandvoort) circuit. The package includes the maps,
F1TENTH vehicle physics and a CPU-rendered onboard RGB camera. No simulator
assets are downloaded at runtime.

## ▍The demo

![Actual onboard RGB frames from the simulator's Spielberg teacher rollout](docs/readme/demo.gif)

This is the CPU camera output from a local teacher rollout. It is not the competition's Godot feed or a qualifying run.

```mermaid
flowchart LR
    A["Bundled circuit and start pose"] --> B["F1TENTH physics"]
    B --> C["RGB camera and speed"]
    C --> D["Local policy"]
    D -->|"Steering and target speed"| B
    B --> E["Lap summary"]
```

## ▍Install and drive

Use Python 3.10–3.13. In a terminal:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install git+https://github.com/Zakee47/cognition-grand-prix-sim.git
git clone https://github.com/Zakee47/cognition-grand-prix-contestant-template.git starter
gp-sim tracks
gp-sim lap --track spielberg --policy ./starter --weights-dir ./weights
```

The last command loads `driver:Drive` from your starter checkout with a
compatible checkpoint in `./weights`. Install any additional dependencies
your own policy uses into the same environment. Only run policy code you trust:
it executes as local Python, not in an isolated service.

To train a Rookie checkpoint for this simulator, use the template's CPU
training commands:

```sh
MAPS="$(gp-sim tracks --path)"
mkdir -p weights
(
  cd starter
  python -m participants.rookie demos --map Spielberg --map-dir "$MAPS" --seed 0 --output ../Spielberg.npz
  python -m participants.rookie demos --map Spa --map-dir "$MAPS" --seed 1 --output ../Spa.npz
  python -m participants.rookie train --demos ../Spielberg.npz --demos ../Spa.npz --output ../weights/rookie.weights.npz
)
gp-sim lap --track spielberg --policy ./starter --weights-dir ./weights
```

The command stops at the first completed lap, collision, or simulated cutoff.
It prints a JSON summary with lap time and track-limit excursions and exits
zero only on a valid lap. The simulation is headless and advances without
waiting for wall clock time. Use `gp-sim lap --help` to see options.

The local camera produces 160×120 RGB frames; it is not the competition's
320×240 Godot camera. Models trained only on the Godot view may need
retraining, and local lap times are not competition results. Solo practice
does not simulate pit stops, tyre strategy, or opponents.

## Map and engine sources

- F1TENTH Gym is vendored from the pinned engine at
  [`67bc6db`](https://github.com/f1tenth/f1tenth_gym/tree/67bc6dbe5826e3160fa97116d4efbb51b7a9670f)
  under the [MIT license](licenses/F1TENTH-Gym-MIT.txt). Map lookup is restricted
  to the installed maps and the headless path does not import a GUI backend.
- Spielberg centreline and racing line are from
  [F1TENTH Racetracks](https://github.com/f1tenth/f1tenth_racetracks/tree/b95c4eff766f6367d66b310ea20cd2c9563712c0/Spielberg)
  ([GPL-3.0](licenses/GPL-3.0.txt)). The bundled centreline uses a fixed road width.
- Spa, Silverstone, and Zandvoort are adapted from
  [TUMFTM Racetrack Database](https://github.com/TUMFTM/racetrack-database/tree/e59595d1f3573b30d1ded6a08984935b957688e0/tracks)
  ([LGPL-3.0](licenses/LGPL-3.0.txt)). The bundled assets rescale survey coordinates
  and widths and rasterize a planar occupancy map.
- Original surveys are in `map-sources/`. To regenerate the bundled
  centreline, PNG and YAML files, run `python map-sources/build_maps.py`
  from a source checkout with the package installed.
