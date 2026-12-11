<h1 align="center">Cognition Grand Prix · Local Simulator</h1>

<p align="center">
  <b>See the track from the cockpit. Drive it with your policy. Check the lap.</b><br/>
  <sub>A headless, CPU-only practice simulator for four Cognition Grand Prix circuits.</sub>
</p>

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square&amp;logo=python&amp;logoColor=white"/>
  <img alt="Environment: Gymnasium" src="https://img.shields.io/badge/environment-Gymnasium-0b3d31?style=flat-square"/>
  <img alt="Physics: F1TENTH Gym" src="https://img.shields.io/badge/physics-F1TENTH%20Gym-111827?style=flat-square"/>
  <img alt="Camera: OpenCV" src="https://img.shields.io/badge/camera-OpenCV-2563eb?style=flat-square&amp;logo=opencv&amp;logoColor=white"/>
</p>

<p align="center">
  <img src="docs/assets/hero.gif" width="480" alt="Onboard camera from a local Spielberg practice lap, showing the car following red-and-white kerbs through a corner"/><br/>
  <sub>Spielberg · Real 160×120 RGB frames from a headless local practice lap, enlarged for display. Not official Godot judging.</sub>
</p>

<p align="center">
  <a href="#overview">Overview</a> ·
  <a href="#the-pipeline-at-a-glance">Pipeline</a> ·
  <a href="#demo--tracks">Demo</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#map-and-engine-sources">Sources</a>
</p>

---

## Overview

Use this simulator to check how a driving policy handles a solo practice lap without connecting to the competition service. The package bundles four circuit maps, runs F1TENTH vehicle physics, and feeds an onboard RGB view to your Python policy. The CLI reports whether the lap was valid and how many track-limit excursions occurred. It runs headlessly, advances without waiting for wall-clock time, and downloads no simulator assets at runtime.

## The pipeline at a glance

```mermaid
flowchart LR
    T["Bundled circuit<br/>map, centreline, runoff"] --> F["F1TENTH<br/>vehicle physics"]
    F -->|"vehicle state"| C["CPU camera<br/>160×120 RGB"]
    C -->|"observation"| P["Local<br/>driving policy"]
    P -->|"steering · target speed"| F
    F -->|"lap ends"| R["JSON<br/>lap summary"]
```

| Stage | What it does |
| --- | --- |
| **Load** | The [CLI](src/simulation/grand_prix/cli.py) selects one of the [bundled circuits](src/simulation/tracks/) and loads your policy from a local directory. |
| **Observe** | The [CPU camera](src/simulation/grand_prix/pov.py) renders a forward RGB frame. The [observation](src/simulation/grand_prix/policy.py) also carries speed and the previous frame when available. |
| **Drive** | The policy returns [steering and target speed](src/simulation/grand_prix/policy.py); the [F1TENTH environment](src/f1tenth_gym/envs/f110_env.py) advances the car. |
| **Report** | The [practice loop](src/simulation/grand_prix/time_trial.py) checks progress, collisions and [track limits](src/simulation/grand_prix/runoff.py) and returns a summary for the CLI. |

## Demo & tracks

<p align="center">
  <img src="docs/assets/circuits.png" width="800" alt="Four labeled circuit outlines: Spielberg, Silverstone, Spa and Zandvoort"/><br/>
  <sub>Outlines derived from the bundled occupancy maps, each scaled to fit.</sub>
</p>

Run on [Spielberg](src/simulation/tracks/Spielberg/), [Silverstone](src/simulation/tracks/Silverstone/), [Spa](src/simulation/tracks/Spa/), or [Zandvoort](src/simulation/tracks/Zandvoort/). The hero shows the starter’s [camera-only planner](https://github.com/Zakee47/cognition-grand-prix-contestant-template/blob/2e364bbd32500f60cd3b542bd6ce4cfd17fde282/participants/cv_planner.py) navigating a section of Spielberg.

Solo practice does not simulate opponents, pit stops, or tyre strategy. The local 160×120 camera differs from the competition’s 320×240 Godot view; a model trained only on the Godot view may need retraining. Local lap times are not competition results.

## Quick start

Use Python 3.10–3.13. From a terminal, install the simulator and run a lap with the contestant template’s camera-only planner (no weights needed):

```sh
git clone https://github.com/Zakee47/cognition-grand-prix-sim.git
cd cognition-grand-prix-sim
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .

git clone https://github.com/Zakee47/cognition-grand-prix-contestant-template.git starter
git -C starter switch --detach 2e364bbd32500f60cd3b542bd6ce4cfd17fde282
gp-sim tracks
gp-sim lap --track spielberg --policy ./starter \
  --entry-point participants.cv_planner:Driver
python -m unittest discover -s tests
```

`gp-sim lap` prints a JSON summary and exits zero only on a valid lap. See `gp-sim lap --help` for options. Only run policies you trust: they execute as local Python, not in a sandbox. Install any extra dependencies your policy needs into the same environment.

### Run a policy with weights

With the starter checkout above, generate training examples and fit a Rookie checkpoint on CPU:

```sh
MAPS="$(gp-sim tracks --path)"
mkdir -p weights
(
  cd starter
  python -m participants.rookie demos --map Spielberg --map-dir "$MAPS" \
    --seed 0 --output ../Spielberg.npz
  python -m participants.rookie demos --map Spa --map-dir "$MAPS" \
    --seed 1 --output ../Spa.npz
  python -m participants.rookie train --demos ../Spielberg.npz --demos ../Spa.npz \
    --output ../weights/rookie.weights.npz
)
gp-sim lap --track spielberg --policy ./starter --weights-dir ./weights
```

The last command uses the default entry point, `driver:Drive`, and loads the compatible checkpoint from `./weights`.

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
- Original surveys are in [`map-sources/`](map-sources/). To regenerate the bundled
  centreline, PNG and YAML files, run [`python map-sources/build_maps.py`](map-sources/build_maps.py)
  from a source checkout with the package installed.
