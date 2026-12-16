# Independent Web Studio RC1 architecture

One independent geometry engine: CadQuery 2.8.0 with OCP 7.9.3.1.1 / OCCT 7.9.3.1. Python 3.13.5 and FastAPI 0.128.2 were executed on Linux. No FreeCAD runtime import. React/Vite/Three.js were not adopted: the existing executable local HTML/CSS/JS stack was retained and modularized; the registry check is in the evidence folder. The actual browser navigation is administrator-blocked in the development host.

```
Browser: state + local WebGL mesh + SVG display + learning math
       │ loopback HTTP, local origin/host + request token
FastAPI ─── private per-request directory ─── child Python process
                                            │
                             trusted STEP / frozen generated fixture
                                            │
                             full topology admission + B-rep checks
                                            │
                           HLRBRep_Algo → HLRBRep_HLRToShape
                                            │
                              normalize visible/hidden coverage
                               ┌────────────┴────────────┐
                         analytic layout             tessellation
                               │                        │
                   SVG/PDF serialization         preview only
                               │
                  XML coordinate readback + PDF structure
```

## Engineering contracts
- Authoritative domain `projection.py`, `layout.py` and `fixtures.py` unchanged. X width, Y depth, Z height. Default front observer −Y; front (x,z), top (x,y), right (y,z), left (−y,z). Right-handed frames rotate in cardinal quarter turns.
- First angle places right to the left and top below the front. Third angle reverses these positions. Common positive scale, millimetres, A4 landscape. Model and coordinate accuracy 0.01 mm; separate sheet-space placement 0.10 mm; physical scale target 0.1% pending print acceptance.
- Full topology tree admission recursively accepts exactly one solid beneath compound containers; rejects standalone topology including vertices, edges, faces, shells, extra solids and unsupported composite structures. Limits remain 10 MiB, 2,000 faces, 10,000 edges, finite volume, model extent ≤10,000 mm, position ≤1,000,000 mm. Native parsing precedes topology limits; no OS memory sandbox.
- Geometry-based OCCT `HLRBRep_Algo` uses explicit `gp_Ax2` observer frames. `HLRBRep_HLRToShape` extracts visible/hidden classes. Visible precedence subtracts coincident coverage. Circular angular intervals and collinear line intervals prevent duplicate or hidden-overlap rendering. Partial circles supported; only verified collinear projected spline poles become straight lines. Elliptical and other unsupported curves reject explicitly. No arbitrary STEP certification.
- `geometry.drawing` reports extracted model-space extents and centering; it no longer calls planned centres independently measured positions. `verify_output.verify_svg` parses the actual emitted XML primitives (lines, circles, restricted SVG circular arcs), transforms actual coordinates back to model space and compares bidirectional coverage, then measures actual view bounds and centres for layout alignment checks. PDF parser checks single A4 page, rotation/UserUnit and vector stroke content. PDF Bézier curves and physical print scale are not independently measured. Display-only overlays never change download bytes.
- Frozen genuine STEP sources permit comparing the same exact bytes. `scripts/rc1_evidence.py` builds and round-trips all sources in a working copy; do not rerun against the frozen package unless intentionally producing a new development candidate.

## Resource/security scope
Loopback only, expected Host and Origin, process-local random request token, one request lock, upload deadline 20 seconds, worker deadline 60 seconds, browser fetch deadline 85 seconds, max output 32 MiB, max preview triangles 150,000. Private temporary directories and child termination/reaping on timeout/cancellation. Upload disconnect is controlled; no arbitrary file paths, arbitrary commands or execution of CAD scripts. Worker stderr retained only as a diagnostic tail on failure; native parser crashes and OS-level resource exhaustion remain possible. No hard memory/disk sandbox; use trusted local input, not a public service. Client disconnect during computation may leave a bounded worker running until its deadline; no persistent jobs.

## Presentation
`app.js` coordinates current/stale/generating/error data; a revision gate ignores obsolete responses and clears exports/metrics on changes. `viewport.js` uses local WebGL depth-tested tessellation with global cardinal camera controls (not engineering observer settings). `sheet.js` provides display-only inspection overlays. `learning.js` is a pure mathematical port validated against the frozen native presentation implementation. `lab.js` handles DOM, animation and controls. No runtime JS libraries/CDNs. Transparent preview is omitted pending browser verification; mesh wireframe is explicitly triangulation, not HLR.
