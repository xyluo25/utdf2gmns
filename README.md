# utdf2gmns

**Convert Synchro UTDF to GMNS and SUMO.**

Georeference a Synchro traffic network, export its lanes, movements, and signal timings, and prepare it for GIS analysis or microsimulation.

[![PyPI version](https://badge.fury.io/py/utdf2gmns.svg)](https://pypi.org/project/utdf2gmns/)
[![Documentation](https://readthedocs.org/projects/utdf2gmns/badge/?version=latest)](https://utdf2gmns.readthedocs.io/en/latest/)
[![DOI](https://joss.theoj.org/papers/10.21105/joss.10619/status.svg)](https://doi.org/10.21105/joss.10619)
[![Archived release DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23817796.svg)](https://doi.org/10.5281/zenodo.23817796)
[![MIT license](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/license/mit)

[**Quick start**](#quick-start) · [Output files](#output-files) · [Read the Docs](https://utdf2gmns.readthedocs.io/en/latest/) · [How to cite](#how-to-cite)

## Installation

```bash
python -m pip install utdf2gmns
```

The project supports Python 3.10 through 3.13. Use a combined Synchro UTDF CSV with network, node, link, lane group, timing plan, and phase data. [Installation guide](https://utdf2gmns.readthedocs.io/en/latest/pages/_installation.html)

## Quick start

Run this example from the repository root with the bundled Bullhead City dataset. An editable install (`python -m pip install -e .`) uses the same checkout as the example. The known intersection coordinate makes this conversion reproducible offline. [Bullhead City UTDF](https://github.com/xyluo25/utdf2gmns/blob/main/datasets/data_bullhead_seg4/UTDF.csv)

```python
from utdf2gmns import UTDF2GMNS

network = UTDF2GMNS("datasets/data_bullhead_seg4/UTDF.csv")
network.geocode_utdf_intersections(
    single_intersection_coord={
        "INTID": "39",
        "x_coord": -114.59807666698381,
        "y_coord": 35.02605198650903,
    }
)
network.utdf_to_gmns(output_dir="output/gmns", incl_utdf=False)
```

For your own file, replace the path and supply one intersection ID with its longitude and latitude. You can also pass a `region_name` to use address-based geocoding. [Geocoding guide](https://utdf2gmns.readthedocs.io/en/latest/pages/_geocoding_intersection.html)

## Output files

| GMNS export | Files |
| --- | --- |
| Network | `node.csv`, `link.csv`, `lane.csv`, `movement.csv` |
| Signal control | `signal_controller.csv`, `signal_coordination.csv`, `signal_detector.csv` |
| Signal timing | `signal_timing_plan.csv`, `signal_timing_phase.csv`, `signal_phase_mvmt.csv` |
| Source data | Six `utdf_*.csv` copies when `incl_utdf=True` (the default) |

The network tables include the official GMNS headers and the UTDF and SUMO extension fields. Empty tables still have headers. `lane_num` increases from left to right, and `sumo_lane_index` preserves the SUMO index. Link `lanes` counts permanent lanes, and `total_lanes` includes added turn pockets. [Export reference](https://utdf2gmns.readthedocs.io/en/latest/pages/_utdf2gmns.html) · [GMNS specification](https://zephyr-data-specs.github.io/GMNS/)

## Run a SUMO simulation

Install SUMO and make `netconvert` available on your `PATH`. After geocoding the UTDF network, use `utdf_to_sumo()` to generate the simulation files. [SUMO installation](https://sumo.dlr.de/docs/Installing/index.html)

```python
network.utdf_to_sumo(output_dir="output/sumo", sim_name="bullhead")
```

Open `output/sumo/bullhead.sumocfg` in SUMO-GUI. The [SUMO export guide](https://utdf2gmns.readthedocs.io/en/latest/pages/_gmns2sumo.html) covers demand modes and optional loop detectors.

## Explore the network

Export a static Matplotlib figure or an interactive Kepler.gl map with the `base` extra. Use the Sigma-X workflow on Windows or macOS with desktop Microsoft Excel to inspect individual signalized intersections. [Visualization examples](https://utdf2gmns.readthedocs.io/en/latest/pages/quick_start.html#visualize-the-network) · [Sigma-X guide](https://utdf2gmns.readthedocs.io/en/latest/pages/_sigma_x.html)

<p align="center">
  <img src="https://raw.githubusercontent.com/xyluo25/utdf2gmns/17d60417d6d2eb5b196d5e7c9d0f49880e2d186f/docs/source/_static/plot_net_keplergl_1.png" alt="Kepler.gl map of Tempe, Arizona, showing links in yellow and network nodes in red" width="520">
  <br><em>The Tempe example viewed in Kepler.gl.</em>
</p>

## Contribute

Contributions to code, examples, and documentation are welcome. For a conversion issue, include your command, package version, and a shareable UTDF sample that reproduces it. [Contributing guide](https://github.com/xyluo25/utdf2gmns/blob/main/CONTRIBUTING.md) · [Issue forms](https://github.com/xyluo25/utdf2gmns/issues/new/choose) · [Early development at ASU Trans-AI-LAB](https://github.com/asu-trans-ai-lab/utdf2gmns)

## How to cite

> Luo, X., Zhang, Y., & Zhou, X. S. (2026). utdf2gmns: A Python Package for Mobility Simulation from UTDF to SUMO. Journal of Open Source Software, 11(127), 10619.
>
> Luo, X., Zhang, Y., Xu, G., Li, W., Wang, R., & Zhou, X. S. (2025). Automating Traffic Microsimulation from SYNCHRO UTDF to SUMO. *2025 Winter Simulation Conference (WSC)*, 2320–2331. IEEE.

For a version-specific software citation, use the archived **v1.2.6** release. [Conference paper](https://ieeexplore.ieee.org/abstract/document/11338949) · [Software archive](https://doi.org/10.5281/zenodo.23817796)
