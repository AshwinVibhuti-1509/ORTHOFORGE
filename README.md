# ORTHOFORGE

**Automated Orthographic View Generation and Interactive Spatial Visualization**

An independent engineering graphics learning platform developed as an experiential learning prototype. ORTHOFORGE combines genuine CAD solids, geometry-based hidden-line removal, interactive model inspection and educational projection visualizations.

## Two ways to use ORTHOFORGE

| | Full engineering application | No-install demonstration |
|---|---|---|
| Location | [`app/`](app/) | [`docs/index.html`](docs/index.html) |
| Built-in models | 38 | 38 |
| New STEP/STP files | Supported within documented admission limits | Not supported |
| CAD computation | Local CadQuery / Open CASCADE | Precomputed genuine CAD outputs |
| Setup | Windows x86-64 Python 3.13 and pinned dependencies | Open HTML in a browser |

The demo includes model exploration and precomputed drawing configurations; it does not run a CAD kernel in the browser. It is intended for static hosting. No public deployment is implied by this repository.

## Full application: Windows

1. Extract or clone this repository to a local folder outside synchronized storage.
2. Confirm `py -3.13 --version` and 64-bit Python.
3. Open `app/` and run `SETUP.cmd` with internet access.
4. Run `START.cmd` and open `http://127.0.0.1:8765`. Keep the terminal running.
5. See [`app/README.md`](app/README.md) for verification and troubleshooting. Do not expose the local server to the network.

The application includes nine workspaces, 17 original engineering fixtures and 21 academic educational reconstructions, first-angle and third-angle arrangements, a spatial laboratory, and SVG/vector PDF export.

## Engineering and evidence

- [Architecture](app/docs/ARCHITECTURE.md)
- [Academic model reconstruction report](app/docs/ACADEMIC1-REPORT.md)
- [User guide](app/docs/ACADEMIC1-USER-GUIDE.md)
- [Known limitations](app/docs/KNOWN-LIMITATIONS.md)
- [Regression tests](app/tests/)
- [Verification evidence](app/evidence/)

The Academic1 development handoff reports 45 Python and 25 JavaScript regression tests passing. This repository assembly verifies release file integrity, not Windows/browser acceptance or production certification. The academic reconstructions contain documented assumptions and are not dimension-certified replicas. The original full release is preserved byte-for-byte in `app/` so its internal package manifest remains valid.

## Release provenance

Application: `2.0-WEB-STUDIO-RC2-UX1-ACADEMIC1`  
Original release archive SHA-256: `52012cdcc27e842d1e69139fcda2ae1c92461ad013daf6692f3b7bda2e134e69`

## Publication and licensing

Keep this repository private until the team has reviewed redistribution rights for the educational model reconstructions, source, bundled predecessor archives, and third-party dependencies. No new license is granted by this repository wrapper. A static site must serve only `docs/`; the local CAD backend is not a public upload service. Review publication permissions before enabling any public deployment.
