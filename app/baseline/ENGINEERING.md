# Engineering implementation and contracts

**Release:** 1.0.0-RC4-R1. This integrated implementation preserves the OF-M00-R1 architecture; it is not a claim of native certification. The original corrective ZIP is preserved byte-for-byte in `baseline/` (SHA-256 `73a3f986643d115094aca2b0468df6e34bf93c743531e281fc2f3c51b72a953c`). No OF-M01–M05 intermediate approval is requested.

## System architecture

```mermaid
flowchart TD
  UI[FreeCAD workbench / Qt Studio] --> S[Session]
  S --> A[STEP admission and immutable snapshot]
  A --> C[FreeCAD Part / Open CASCADE B-Rep]
  S --> L[Pure domain frames and A4 layout]
  C --> T[Native TechDraw exact-mode views]
  L --> T
  T --> V[Native edge extraction + validation]
  V --> E[TechDraw SVG/PDF export]
  UI --> LAB[Independent projection learning lab]
  L --> LAB
```

| Source | Responsibility |
|---|---|
| `Init.py`, `InitGui.py`, `package.xml` | Legacy host entry/registration and metadata |
| `domain/projection.py` | Cartesian vectors, right-handed frames, bounds, tolerance constants |
| `domain/layout.py` | Shared scale, sheet-space placement and independent native-range comparison |
| `domain/fixtures.py` | Analytical S-series specifications |
| `adapters/admission.py` | Pre-parser format, regular file, size, header, digest |
| `adapters/cad.py` | Snapshot import, single-solid admission, bounds/volume and integrity |
| `adapters/environment.py` | Native runtime fingerprint/version gate |
| `adapters/examples.py` | Reproducible native CSG fixture generation and STEP round trip |
| `adapters/techdraw.py` | Native fresh view creation, readiness and validation, extracted curve metadata |
| `adapters/template.py` | Original dynamic XML sheet and labels |
| `adapters/export.py` | Native export, structural sanity check, safe publication |
| `application/session.py` | Current generation and source lifecycle |
| `ui/studio.py`, `ui/education.py` | Qt workbench and original learning lab |

## Coordinate contract
World coordinates X=width/right, Y=depth/rear, Z=height/up, model units mm. Observer outward normal n is the vector from object toward observer; rays travel along -n. With horizontal u and vertical v, u×v=n and p maps to (p·u,p·v). Default front observer -Y. Front (x,z); Top (x,y); Right (y,z); Left (-y,z); diagnostic Rear (-x,z). Other front observers use consistent quarter-turns about Z with vertical Z fixed. No arbitrary oblique or auxiliary views in RC3. For each supported cardinal frame, projected bounds are obtained independently from eight corners of world axis-aligned bounds. That is exact for cardinal coordinate extents; it would not generally be exact for arbitrary rotated frames.

First angle: right view to left of front, left to right, top below. Third angle reverses placement, not geometry. Layout uses Y-up sheet coordinates. Scale s = paper length/model length, no perspective. Native TechDraw centers/scales the B-Rep before HLR; pinned 1.1.4 source exposes `getVisibleEdges(True)` / `getHiddenEdges(True)` for Y-up. RC3 expects already-scaled local native geometry centered on the projected envelope, as indicated by the pinned source. It checks that assumption rather than adapting an incorrect result by reflection or scale fitting. SVG template text uses Y-down conversion `210-y`. A native view with an unexpected extent/centering fails validation; there is no fallback to hand-drawn edges.

### Numerical policy
- Frame normalization and orthogonality: 1e-10. Pure coordinate math reference: 1e-9 mm.
- Model extent and projected extent, centered native range and model-coordinate alignment: 0.01 mm in model space. Fixture radius/centre and feature-segment coverage: 0.01 mm.
- Sheet placement/alignment: independent 0.10 mm allowance for layout representation. Cross-view origin discrepancy must satisfy BOTH model and sheet targets; smaller scale cannot conceal a model-space error.
- Volume smoke comparison: 0.1 mm³. Drawing scale target: 0.1% physical error, native/manual verification pending.
- No BIS/ISO compliance claimed. Native numerical tolerances are not manufacturing tolerances.

## Import algorithm and scope
1. Reject non-STEP/STP before loader; existing regular file, >0 and ≤10 MiB, STEP physical-file header. Snapshot bytes and hash; parse a private temporary copy with Part.read, not the original file.
2. Accept exactly one solid (single-child compound wrappers allowed); reject ambiguous residual objects, surfaces and multiple solids. Maximum 2,000 faces and 10,000 edges after parser. Require validity and finite positive volume. Record exact optimal bounds and topology counts. Verify original hash again before generation/export.
3. Create native Part::Feature in a uniquely named scratch document. Generate all four views from its real Shape. No native FCStd loading or scripted/linked documents. Scratch docs are NOT security sandboxes; trusted local STEP only. Native parsing can still crash or hang before post-parser validation. No claim that header checks detect malicious inputs. File complexity limits are proposed conservative caps, not benchmarked. Do not import untrusted external geometry.

## Drawing algorithm and readiness
A4 landscape 297×210 mm. Original template uses 10 mm frame, title/footer and reserved gaps. A common scale fits three horizontal columns and two vertical rows with view labels. Automatic scale ≤1; manual valid positive scales that fit. Four DrawViewPart objects with explicit Direction, XDirection, exact HLR (`CoarseView=False`), `Perspective=False`, no seam/iso/smooth lines; `HardHidden` follows the toggle. Native geometry is preserved in TechDraw (edge sampling in evidence is a fingerprint only, not rendering). Smooth/tangent edge treatment, arbitrary curves and view styles require independent verification.

Each change produces a fresh native document and views, avoiding old geometry from previous configurations. Poll Qt events excluding user input, require valid native ranges and three matching full extracted-edge record samples; 60-second cooperative deadline. This is observational readiness, not a C++ future join. Native C++ calls and teardown can block outside the deadline. Native geometry and settings are compared again before export; source SHA-256 is checked. A successful readiness/extent check is not proof of arbitrary-model HLR correctness. Fixture-specific independent native segment and circle oracles are supplied in `tests/native_oracles.py`.

Exports use TechDrawGui native APIs into a temporary file in destination directory; SVG validation checks namespace, A4 dimensions, viewBox and graphical content in the pinned native DrawingContent group outside the template. PDF checks startxref, A4 page size and content; optional pypdf provides strict parsing, otherwise a conservative classic-xref structural check is used. Neither path certifies rendering or scale. Hash recorded. Existing file replacement requires confirmation; new path published with no-clobber hard link. No fabricated SVG/PDF export included. The native page template may be edited outside Studio, which is outside supported workflow; regenerate for an authoritative drawing. Global TechDraw style preferences are not modified; verify dashed hidden line styles, page labels and physical scale on Windows.

## Dependency matrix
Windows 11 x86-64, official FreeCAD 1.1.4 py311 build, bundled Python 3.11, bundled PySide/Qt/OCCT/TechDraw (actual versions recorded on Windows). No pip packages or runtime internet. FreeCAD 26.3 is deferred compatibility candidate, not admitted. Original source/resources only; no copied third-party FreeCAD assets or runtime binaries. Official FreeCAD/OCCT/Qt/Python licenses apply to separately installed dependencies; team must approve license for original project code before public distribution.

## Fixture register
Auditor G01–G08 definitions supplied in OF-AUD-003 are implemented separately in `AUDITOR_FIXTURES`. See `examples/SERIES-G-SPECIFICATIONS.json` and `docs/G-SERIES-ORACLES.md`. Supplementary S01–S07 and S09 retain the corrective definitions; S08 now has a deterministic construction, an independent volume expression and explicit selected feature oracles. See `examples/SERIES-S-SPECIFICATIONS.json`. STEP files generated natively, not synthetic text or meshes.

## Reproducibility and evidence
On a developer host with ordinary Python (only for non-native checks): set `PYTHONPATH` to `addon/ORTHOFORGE`, then run `python -B -m unittest discover -s tests -v`. `scripts/VERIFY_NATIVE.FCMacro` is executed only inside FreeCAD and re-runs bundled pure tests before exercising native workbench registration, all seventeen round trips, actual projection geometry, SVG/PDF exports, orientation/scale/hidden controls, translation/rotation, invalid STEP and export/session guards. Failed runs stop at the first native failing case and retain evidence. Host tests include constructed geometry records and mocked session adapters; neither is native CAD execution. Preserve exact source and independent audit baseline; do not convert test failures into conditional passes by changing tolerances.

## Technical sources
- FreeCAD 1.1.4 official announcement: https://www.freecad.org/news/freecad-1-1-4-released/
- Official assets: https://github.com/FreeCAD/FreeCAD/releases/expanded_assets/1.1.4
- FreeCAD security advisories: https://github.com/FreeCAD/FreeCAD/security/advisories/GHSA-9624-pf2m-8cgg and https://github.com/FreeCAD/FreeCAD/security/advisories/GHSA-9vjf-h8f4-c229
- Workbench registration: https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Workbench_creation.md
- Local installation: https://www.freecad.org/dev/academy/guides/install/
- TechDraw view and native export: https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/TechDraw_View.md and https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/TechDrawGui_API.md
- Pinned source for view geometry: https://github.com/FreeCAD/FreeCAD/blob/1.1.4/src/Mod/TechDraw/App/DrawViewPart.cpp and https://github.com/FreeCAD/FreeCAD/blob/1.1.4/src/Mod/TechDraw/App/DrawViewPartPyImp.cpp
- Pinned centroid implementation: https://github.com/FreeCAD/FreeCAD/blob/1.1.4/src/Mod/TechDraw/App/ShapeUtils.cpp
- Open CASCADE: https://dev.opencascade.org/

## RC2 focused corrections
`tests/geometry_compare.py` checks geometry coverage in both directions in normalized model coordinates. Collinear interval union and circular angular interval union are independent of edge order and segmentation. Unsupported exact curve classes fail closed in these regression comparisons; production native TechDraw remains the CAD backend. `native_oracles.py` reports complete coverage versus selected-feature smoke scope per result. Native convention and hidden-line invariance tests now compare actual geometry, not just counts. The pinned FreeCAD source for SVG scene grouping and page dimensions is `https://github.com/FreeCAD/FreeCAD/blob/1.1.4/src/Mod/TechDraw/Gui/QGSPage.cpp` (saveSvg/postProcessXml). The PDF fallback is not a general parser; optional pypdf is a validation capability, not an installation requirement.

Session states are No model, Generating, Current and validated, Stale and Failed. Settings changes invalidate current results immediately and schedule regeneration. Drawing navigation and export are disabled while stale; source measurements, report and learning-lab live results clear. A failed import discards the old result and source; a failed regeneration discards the old drawing and retains source for retry. The monitor checks current native state and source approximately every two seconds while Studio is visible; this is not an atomic external edit watcher. Old scratch tabs may remain visible during pending regeneration, but Studio labels them stale and does not offer navigation/export. Native UI acceptance is still required.

## RC3 final focused verification correction (OF-AUD-004)
Coverage checks consolidate collinear intervals and circular angular intervals on the same supporting geometry using a tight floating-point identity threshold (1e-9 in model coordinates/direction comparisons). They then measure the total distinct uncovered length per comparison direction against a single 0.01 mm budget rather than applying a fresh tolerance to each short edge. Visibility classes remain separate and disjointness uses aggregate overlap. Short edges remain representable. This is a conservative line/circle coverage comparator, not a general curve equivalence engine.

SVG validation walks from the root into the native DrawingContent group, respecting ancestor display and group opacity, inherited visibility/stroke/stroke-opacity/stroke-width and supported inline presentation declarations. The PDF classic fallback scans the conventional catalog and root/leaf page dictionaries, verifies parent relationships, effective inherited page boxes and rotation, rejects unsupported indirect page configuration and non-unit UserUnit, and checks the media/crop intersection. Optional strict pypdf applies equivalent physical page checks. Neither validator is a full renderer. The two native 1:1 versus 1:2 scale cases for OF-S04 and OF-S09 preserve all other settings; they require normalized geometry equality and independent feature/extent checks. These cases remain unexecuted on the host.

## RC4 presentation-only branch

`ui/presentation.py` contains pure model-library metadata, metrics formatting, camera and unfolding math, animation state, guide state and scoped theme generation. `ui/studio.py` implements a themed workspace switcher and delegates native actions to the existing `Session`. `ui/education.py` uses Qt painting and timers on the GUI thread. No CAD/backend contract was changed. The animation target uses authoritative layout positions, the schematic start uses observer-relative plane coordinates, and intermediate frames linearly interpolate screen positions. This is an educational illustration, not a physical rigid fold or HLR result. The native Qt smoke case and manual acceptance checks are unexecuted.

## OF-AUD-006 focused Studio refinement

The initial plane position uses the signed min/max depth of the educational reference cube along each outward normal, with 10 mm clearance. First angle uses the far side; third angle uses the observer side. Local point projection and 1:2 sheet endpoints are unchanged. Explicit palette luminance checks cover enabled primary button text and important text/status backgrounds. The guided stage captures immutable per-view native count snapshots from `Session.checked()` for visible-only and then hidden-enabled, keyed by STEP path/digest, observer, convention and actual scale. No native backend or tolerance changes. A comparison is cleared by any invalidation/regeneration, failed generation, Previous or Reset; the successful pair leaves hidden lines enabled. Native Qt sequencing remains pending.
