# Demonstration, viva and team contribution template

## Demonstration script
Use after native startup has succeeded. If a native feature fails, disclose the error rather than substituting a screenshot or pre-made drawing.

| Stage | Demonstrator action and explanation |
|---|---|
| 1 — Objective | "ORTHOFORGE automates genuine 3D CAD-to-2D orthographic projections and teaches the coordinate transformations." |
| 2 — Native input | Open workbench; load OF-S04 or import a trusted unfamiliar STEP. Show the genuine solid in the native 3D tab and measurements/volume. |
| 3 — Drawing | Open A4 drawing. Identify front, top, right and left; explain right-left reversal and top below in first angle. Show radius and concealed features using native drawing, not a static illustration. |
| 4 — Controls | Toggle hidden lines, change observer and scale, compare third angle, then return to first angle. Explain common scale and the difference between zoom and drawing scale. |
| 5 — Learning | Open HP/VP/PP lab, set point (22,16,28), show coordinates, explain dot products, compare native counts from Studio. |
| 6 — Independent check | Load OF-S09; demonstrate visible front pocket vs rear-hidden feature, and left/right difference. Show validation report. |
| 7 — Output | Export SVG and PDF to a new file, open both, explain that physical-scale verification and independent audit are separate from export completion. |
| 8 — Limitations | State actual native results and supported single-solid STEP scope. No fabricated results or standard certification. |

## Viva questions and answers

| Question | Answer |
|---|---|
| What is orthographic projection? | Projection by parallel rays normal to the receiving plane; depth does not cause perspective shrinking. |
| What are HP, VP, PP? | Horizontal XY, vertical XZ and profile YZ planes in our canonical model coordinate system. |
| Why first angle? | It is the project's default engineering convention; the top is below front and the right view lies to the left. |
| What changes in third angle? | View placement; a given view's local projection coordinates stay unchanged. |
| What is the front view formula? | For observer -Y, (x,z). |
| Why is left view (-y,z)? | Its outward observer normal is -X, so horizontal basis is -Y to preserve a right-handed frame. |
| What does u×v=n mean? | It ensures a consistent right-handed viewing orientation and guards against unintended reflection. |
| How is arbitrary front selection handled? | Four cardinal horizontal observer choices rotate the entire frame consistently about Z. |
| Why is the application not a screenshot tool? | Views derive from actual native B-Rep geometry using TechDraw and HLR, not camera screenshots. |
| What is B-Rep? | A geometric solid representation with surfaces, edges and vertices plus topology. |
| Why STEP? | It supports interoperable CAD geometry and is the initial trusted single-solid admission format. |
| Why not STL? | Mesh triangles do not retain the same analytical CAD curves and topology. |
| What is HLR? | Hidden-line removal/classification determines what geometry is visible or obscured along a viewing direction. |
| Why use FreeCAD? | It provides established CAD/HLR capabilities, a native viewport, Qt and export, avoiding reimplementation of an industrial kernel. |
| How are hidden lines shown? | Native TechDraw HardHidden controls hidden hard edges; actual dashed appearance must be checked in the output. |
| How do you detect invalid imports? | Pre-parser file format/size/header checks plus native solid validity, count, topology complexity and finite positive volume. |
| What does SHA-256 establish? | It fingerprints file bytes, enabling source-preservation and package-integrity checks; it does not prove geometric accuracy. |
| How is alignment validated? | Compare extracted native extents and mapped model origins across aligned views, enforcing independent model and sheet tolerances. |
| How do we avoid stale geometry? | Create fresh native views and require consistent valid geometry over repeated samples before export; timeout is cooperative. |
| What is the difference between 1:2 and zoom? | 1:2 means half physical paper length; zoom changes on-screen magnification only. |
| How do you test a through hole? | Use independent expected centre/radius and hidden tangent locations, not just counts or another TechDraw drawing. |
| What is special about the learning lab? | Independent projection mathematics and interactive plane/point/layout explanation, plus live native count and consistency data. |
| Can you claim ISO/BIS compliance? | No; only specified project contracts are implemented and verification remains required. |
| What remains to be done? | Native Windows and independent audit, physical export validation, authoritative G fixtures, further engineering scope only after certification. |

## Team contribution record (fill in actual work only)

| Team member name / USN | Actual responsibilities | Concrete evidence (files, models, tests, screenshots, commit references) | Date / verification |
|---|---|---|---|
| ____________________ | ____________________ | ____________________ | ____________________ |
| ____________________ | ____________________ | ____________________ | ____________________ |
| ____________________ | ____________________ | ____________________ | ____________________ |
| ____________________ | ____________________ | ____________________ | ____________________ |

Suggested division, not a claim of completed contributions: integration and UI; analytical projection and validation; CAD fixtures and manual drawings; academic documentation and testing. Each teammate should personally inspect a real model, explain the coordinate contract and record verifiable work. Use only actual names and actual completed contributions.
