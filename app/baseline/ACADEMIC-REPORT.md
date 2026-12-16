# ORTHOFORGE — Engineering Projection & Spatial Visualization Studio
**RV College of Engineering, Bengaluru | Computer Aided Engineering Graphics | EL-1 — Automated Orthographic View Generator**
**Release: 1.0.0-RC4-R1 — Native Windows Acceptance Pending**

## Abstract
Orthographic projection converts three-dimensional object geometry into two-dimensional views using parallel projection rays. Constructing and interpreting multiple aligned views is an important engineering graphics skill. ORTHOFORGE is a FreeCAD-integrated application designed to import genuine single-solid STEP models, generate four principal orthographic views on a common A4 sheet, inspect geometry and visualize the mathematical transformations underlying the drawings. The engineering projection uses FreeCAD TechDraw and Open CASCADE geometry processing; an independent mathematical module computes viewing frames, sheet layout, model-coordinate alignment and educational point projections. A deterministic supplementary model library and independent analytical tests support verification. The release contains the integrated software and test procedures; development-host syntax and pure-Python checks have been executed, while native Windows results and engineering certification are pending.

## Problem statement
Students must understand how objects relate to horizontal, vertical and profile planes and how hidden geometry appears in principal views. Manual drawing can introduce incorrect viewing direction, inconsistent scaling and misplaced views. Existing CAD packages automate drawings, but a dedicated educational workflow can connect the native geometry to transparent coordinate calculations and explicit alignment checks.

## Objectives
Automate valid STEP/STP import and front/top/right/left projections; use first-angle as default; maintain correct viewing directions, common scale and inter-view alignment; visualize native CAD geometry and concealed features; provide model measurements, original learning functionality and native SVG/PDF export; test analytical fixtures and document limitations. Keep the software local, free of paid runtime services and reproducible on the chosen Windows FreeCAD environment.

## Literature and existing tools
FreeCAD TechDraw generates geometry-based engineering drawings, with programmable views, hidden-line controls and native export. Open CASCADE provides boundary-representation geometry and projection operations. OpenSCAD is useful for programmatically defined geometry, but a native FreeCAD workbench avoids a separate geometry stack for STEP and interactive drawing. Commercial CAD packages offer established drawing workflows but are not necessary dependencies. Manual CAEG exercises remain the independent educational reference for orientation, alignment and first-angle convention. ORTHOFORGE does not claim to invent hidden-line removal or outperform established CAD software; it integrates these capabilities with teaching-specific explanations and validation.

## Novelty and differentiation
The learning laboratory shows HP/VP/PP, interactive orthogonal point coordinates, view arrangement and physical scale explanation using independently implemented mathematics. The Studio displays native edge counts and checks model extents, centering and shared coordinate alignment. A native STEP model and its projection are not replaced with a schematic. The value is the guided workflow from import through explanation, comparison, validation and export.

## Methodology and system architecture

```text
Trusted STEP/STP → admission + SHA-256 → native Part shape
                  ↓
            bounds / volume / validity
                  ↓
    independent frames and A4 scale/layout → TechDraw four native views
                  ↓                            ↓
         independent geometry checks ← native visible/hidden edge records
                  ↓
           Studio / native drawing → SVG / PDF

    Independent mathematics → point inspector / plane visualization / learning lab
```

The pure mathematical domain has no FreeCAD or Qt dependency. The session coordinates CAD adapters, drawing creation and exports. FreeCAD supplies native interactive 3D and TechDraw page tabs, and bundled Qt supplies the dock. Original A4 SVG labels and metadata are generated from the drawing settings. For detailed modules and technical sources see `ENGINEERING.md`.

## Mathematical principles
Let P=(x,y,z). The right-handed Cartesian axes correspond to width, depth and height. For each view, select an orthonormal right-handed frame (u,v,n), with n toward the observer. Orthographic image coordinates are (P·u,P·v); the depth coordinate P·n is not used to introduce perspective scaling. For -Y as front, the principal transformations are Front=(x,z), Top=(x,y), Right=(y,z), Left=(-y,z). For example, P=(22,16,28) gives Front=(22,28), Top=(22,16), Right=(16,28), Left=(-16,28). Other cardinal directions are consistent rotations about Z.

In first-angle placement, right is left of front, left is right, and top is below. Third-angle changes sheet placement, not the local geometry. At drawing scale s, a model length L becomes sL on paper; 60 mm becomes 30 mm at 1:2. A 297×210 mm A4 sheet reserves header/footer and gaps. Model alignment error ≤0.01 mm is separately checked from sheet alignment ≤0.10 mm, and actual physical export scale requires independent measurement to the 0.1% target.

## Implementation algorithms
**Import:** reject invalid paths, extensions, headers or sizes before native parsing; snapshot admitted bytes; use Part to load and validate exactly one solid; calculate bounds, volume and topology counts; verify original hash.
**Projection:** determine viewing frames and projected extents; find common scale; arrange four view centers; configure exact-mode TechDraw views using source B-Rep, Direction, XDirection, scale, hidden hard edges and orthographic projection; wait for stable native geometry; compare extracted bounds and cross-view coordinates. No manual projected images are used.
**Education:** draw schematic Cartesian planes; compute point projection coordinates using dot products; demonstrate first-/third-angle layout and scale independently. Show native visible/hidden counts only after actual CAD generation.
**Export:** revalidate source and drawing, request TechDraw native export, check basic structure, hash and publish with explicit overwrite handling. Verify visual/physical quality separately.

## Test methodology and actual results
Host tests include synthetic adversarial geometry, mocked session state, manifest policies, strict structural exports and independent expected point transforms, basis invariants, layout, randomized fit/no-overlap, scale, fixture volume expressions, input admission, template escaping, output structural checks and baseline preservation. Actual host results are recorded in `../evidence/`. Native Windows procedure tests registration, generated genuine STEP fixtures, geometry validity, volume, dimensions, native edge classification, independent feature locations, curves, exports, negative inputs and session lifecycle. Physical export scale, offline operation and visual checks are required in `ACCEPTANCE.md`. There are **no native experimental results or screenshots available yet**. The team must insert measured evidence after running the unchanged candidate. Do not write "100% accurate" or claim faculty acceptance before results exist.

| Measurement | Analytical expectation | Actual native value | Status |
|---|---|---|---|
| OF-S01 volume | 72,000 mm³ | Not measured | Pending |
| OF-S04 volume | 72,000 − 2,560π mm³ | Not measured | Pending |
| OF-S04 front circle | Radius 8 mm, centre (22,12) | Not measured | Pending |
| OF-S09 pocket depth | 11 mm | Not measured | Pending |
| A4 physical export size | 297×210 mm | Not measured | Pending |
| 1:2 OF-S01 front | 30×15 mm | Not measured | Pending |

## Limitations and future scope
The project supports trusted single-solid STEP/STP and cardinal principal views. It does not certify arbitrary CAD models, unsupported formats, manufacturing tolerances, automatic dimensioning, complex assemblies, section views or all curved-geometry cases. FCStd is disabled before loading. Native Windows and independent audit remain mandatory. Future development may add reviewed FCStd handling, dimension annotations, sectional/auxiliary views, richer model correspondence, isolated parsing and cross-version support after the academic MVP is certified.

## References
1. FreeCAD Project, FreeCAD 1.1.4 release announcement, 28 September 2026: https://www.freecad.org/news/freecad-1-1-4-released/
2. FreeCAD documentation, Workbench creation: https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Workbench_creation.md
3. FreeCAD documentation, TechDraw View: https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/TechDraw_View.md
4. FreeCAD documentation, TechDraw GUI API: https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/TechDrawGui_API.md
5. FreeCAD 1.1.4 source, DrawViewPart and Python bindings: https://github.com/FreeCAD/FreeCAD/tree/1.1.4/src/Mod/TechDraw/App
6. Open CASCADE Technology official site: https://dev.opencascade.org/

This report is an editable project report draft. Fill in genuine team names, measured results and institution-specific formatting only after verification; no faculty rubric or individual contribution has been assumed.

### Studio Edition presentation enhancement
RC4 adds a local themed workspace, categorized fixture library, metric cards, structured validation tables, an interactive point inspector and schematic unfolding, relative scale and hidden-line teaching graphics, and guided live demonstration stages. The original projection mathematics and CAD backend are unchanged. The pedagogical visuals are not native HLR results. Native verification and educational usability evaluation are still outstanding; no experimental results are invented.

The RC4-R1 focused refinement distinguishes first-angle and third-angle spatial plane placement at the animation start, improves light-theme button contrast, and uses two validated native drawings for the guided hidden-line comparison. The geometry and sheet endpoint calculations are unchanged. Native observations and usability results remain pending.
