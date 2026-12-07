# Changelog

## Unreleased - 2026-12-07

### Added

- Export all six official GMNS signal CSVs from `UTDF2GMNS.utdf_to_gmns()` and write identical per-node signal data to `signals.json` and `signal.json`. The signal CSVs share controller timing across intersections and reference exported movements, detector links, and lanes. A combined UTDF snapshot becomes one all-day timing plan per controller. Detector distances are expressed in meters.
- Added the exporter in `utdf2gmns/func_lib/gmns/generate_gmns_signals.py` and connected it in `utdf2gmns/_utdf2gmns.py`. Updated `README.md`, `docs/source/pages/_utdf2gmns.rst`, and `docs/source/pages/quick_start.rst` with the output files and defaults.

### Fixed

- Read phase timing by record name in `utdf2gmns/func_lib/sumo/signal_intersections.py` so sparse or reordered controller rows retain their correct values. Clean padded UTDF headers in `utdf2gmns/func_lib/utdf/read_utdf.py` so blank trailing columns and invalid rows are removed during loading.

### Validation

- All 58 tests pass, including updated loader coverage in `tests/test_UTDF2GMNS_class.py` and signal-table coverage for shared controllers, timing and coordination, protected and permitted movements, right turns on red, split-link detectors, and empty exports in `tests/test_gmns_turn_bay.py`.
- All six CSV headers match the published GMNS schemas. End-to-end exports for Bullhead City, Chattanooga, Tempe, Phoenix AM, and Grand Avenue AM passed signal primary key and reference checks. The Tempe export contains 227 controllers, 1,082 timing phases, and 1,942 detector records.
- The strict Sphinx HTML build and `git diff --check` pass. Ruff checks pass on the signal generator, signal parser, UTDF reader, and GMNS signal tests. Existing unused imports in the conversion class and an unused variable in a class test still produce Ruff findings.

### Network CSV exports

- `utdf2gmns/func_lib/gmns/generate_lane_movement.py` writes every official GMNS node, link, lane, and movement column before the extension columns. All four files keep their headers when empty. Source values populate supported fields, including link direction, street name, grade, length, and free-flow speed.
- GMNS lane numbers increase from left to right and use negative numbers for dedicated left-turn and U-turn lanes. Movement lane ranges and detector lane references use those numbers. `sumo_lane_index`, lane IDs, and movement index lists retain the SUMO indexing. `lanes` counts permanent lanes and `total_lanes` includes added pockets, including on approaches exported without a split.
- `utdf2gmns/func_lib/gmns/generate_gmns_signals.py` maps detector lanes through the exported lane table. `README.md` and `docs/source/pages/_utdf2gmns.rst` document the fields and units. `tests/test_gmns_turn_bay.py` covers schema headers, lane order, turn-pocket counts, movement and detector references, and empty exports.
- Fresh Bullhead City, Chattanooga, and Tempe exports matched all 54 official columns across the four network tables. Header, primary key, topology, lane range, permanent-lane count, and detector-reference checks passed. Tempe excluded added pockets from the permanent count on 726 links.
- The strict Sphinx build passed. The full test run had 59 passes and two existing JSON assertions that failed because the current workspace has signal JSON writing disabled.

### Documentation refresh

- Reworked `README.md` and `docs/source/index.rst` around a reproducible Bullhead City example and direct links to the GMNS, SUMO, and visualization workflows. Preserved the versioned Zenodo citation and project credits.
- Updated the installation, quickstart, export, signal conversion, and citation pages under `docs/source/pages/`. Matched the examples and API docstrings in `utdf2gmns/_utdf2gmns.py` to the CSV outputs and SUMO workflow in the current checkout.
- Updated `docs/source/_static/custom.css` with responsive layouts, system typography, light and dark colors, and visible keyboard focus. Excluded the requirements manifest from Sphinx's document discovery in `docs/source/conf.py`.
- Verified the GMNS and SUMO examples with the bundled UTDF file. They produce ten GMNS CSVs and a SUMO configuration with valid input paths.
- The strict Sphinx build passed. Checked rendered links and images, desktop and mobile layouts, dark mode, keyboard focus and navigation, and the mobile menu.

### Documentation build and figures

- Added `docs/source/requirements.txt` for Read the Docs. Wired it into `.readthedocs.yaml`, kept `requirements_readthedocs.txt` as a forwarding file, and updated the installation guide and dependency checks.
- Pinned the `README.md` image to a published GitHub commit. The Sphinx pages now link to their GitHub Raw originals and bundle 15 figures in HTML, EPUB, and LaTeX. `docs/source/conf.py` skips the legacy static RST during document discovery and excludes unsupported assets from EPUB packaging.
- Confirmed that all 18 GitHub Raw asset URLs return HTTP 200 with image content types. Both the wheel and source archive passed `twine check --strict`, and the PyPI README renderer retained the figure and its alt text in both.
- The requirements resolved for Linux with Python 3.12. Five dependency tests, Ruff, strict Sphinx HTML, EPUB, and LaTeX builds, and whitespace checks on the source changes passed. The repository-wide whitespace check flagged separate generated HTML changes under `docs/source/_build`. Local PDF compilation requires `cmap.sty`, which is missing from the installed TinyTeX distribution.

## Unreleased - 2026-10-31

### Branch synchronization

- Merge `dev` at `ce550d8` into `main`, excluding every file under `paper/` and leaving the `joss` branch unchanged. Keep the current README and published Zenodo DOI badge.
- Bring in the Chattanooga and additional Tempe datasets, generated examples, documentation assets, GitHub documentation context, geocoding return documentation, and geographic utility functions from `dev`.
- Resolve overlapping older SUMO changes in favor of `main`'s current conversion APIs, signal/turn-bay implementation, reproducible tutorial, Bullhead map, and newer `utdf2gmns_datasets` submodule revision. Preserve the existing `point_on_line` utility name and correct the imported documentation link URL.

### Documentation

- Add the published, version-specific Zenodo DOI `10.5281/zenodo.23817796` and its DOI badge to the README for the final JOSS archive check.

### Validation

- Branch synchronization: 56 tests pass with one existing pandas warning; the Sphinx HTML build succeeds; 24 incoming XML/configuration files parse successfully, and both imported UTDF inputs load with nonempty intersection lists (26 Chattanooga and 756 Tempe intersections). The Tempe input also emits formatting warnings from the existing parser. Ruff passes for the changed utility, geocoding, and test modules. The documentation configuration retains its four pre-existing Ruff findings, and imported datasets retain their original whitespace warnings.
- Confirm that the DOI resolves publicly, DataCite lists it as findable for version 1.2.6, and the badge returns SVG successfully. Match the archive title, author order, ORCIDs, affiliations, and MIT license to the manuscript.
- Confirm that all 38 archived runtime source files match release v1.2.6, allowing line-ending differences. The archive ZIP contains the runtime package only; it does not include the tutorial dataset, manuscript, or repository installation files. No runtime code changed, so application tests were not rerun.

## Unreleased - 2026-10-08

### Documentation

- Synchronize the README, contribution guide, issue configuration, and framework images from `joss` into `main`, keeping all files under `paper/` excluded from `main`.
- Document collaborative project conception, another developer's signal-conversion contributions, DOE-supported Real-Twin research use, and improvements prompted by JOSS review feedback in the paper's Research impact statement.
- Add references to the contribution, public feedback, Real-Twin project, and Sim2Signal's citation of the UTDF-to-SUMO workflow;
- Refresh the local manuscript preview and document its build commands and preview metadata in the paper folder.

### Validation

- Verify that the synchronization changes only the six intended files outside `paper/`, matches `joss` except for this changelog record, includes valid YAML and documentation assets, and passes `git diff --cached --check`.
- The existing test suite passes in the `ug` environment: 53 passed, with one existing pandas warning about non-unique columns.
- All 21 manuscript citation keys resolve without duplicate bibliography entries; the manuscript contains approximately 1,675 words including the tutorial and excluding metadata and references.
- The edited support configuration parses successfully, and the local seven-page PDF compiles and passes visual inspection.
- Official JOSS Docker rendering was not run because the Docker daemon is unavailable. The reviewer response is saved locally for posting after the revisions are published on `joss`.

## Unreleased - 2026-10-07

### Fixed

- Restore explicit Setuptools package discovery and package-data rules so distributions include the `utdf2gmns` Python sources and Sigma-X workbook/CSV assets while excluding repository tests.
- Constrain Setuptools below version 82 when installing the optional Kepler.gl visualization dependencies because the latest stable Kepler.gl release still imports the removed `pkg_resources` module.
- Fix reStructuredText list and docstring indentation and exclude generated documentation output from Sphinx source discovery.
- Align Read the Docs installation and optional-workflow guidance with the current package extras, platform support, and external application requirements.
- Make the recommended paper citation directly copyable and horizontally scrollable on the Read the Docs support page.

## Unreleased - 2026-10-06

### Fixed

- Treat Sigma-X visualization as an explicit Windows/macOS-only optional feature, skip it cleanly on Linux, and report its actual success status instead of raising an xlwings interactive-mode error.
- Keep the platform-specific xlwings dependency out of the general `base` extra and leave the Sigma-X tutorial step disabled by default.

## Unreleased - 2026-08-26

### Fixed

- Include the geocoder, GeoPandas, and Shapely runtime dependencies in default installations so the tutorial can generate GMNS links without silently returning `None`.
- Keep the tutorial's optional SUMO conversion disabled by default and document in both the tutorial and conversion output that SUMO's `netconvert` executable must be available on the system `PATH` before enabling it.

## Unreleased - 2026-08-25

### Fixed

- Report a clear, actionable `ImportError` when `geopy` is unavailable during node geocoding instead of returning `None` and later raising an unrelated unpacking error.
