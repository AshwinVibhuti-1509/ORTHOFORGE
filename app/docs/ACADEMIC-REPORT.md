# ORTHOFORGE — Independent Engineering Graphics Studio
RV College of Engineering · CAEG EL-1 · Automated Orthographic View Generator

## Abstract
ORTHOFORGE converts genuine STEP boundary-representation models into aligned engineering views. The independent Web Studio uses a local Open CASCADE kernel through CadQuery/OCP and serves interactive visualization, four engineering projections and vector drawings in a browser. An educational laboratory shows mathematical projection coordinates and observer-relative plane arrangements. This RC1 is an academic candidate, not a certified manufacturing tool. Linux experiments used genuine CAD; browser and Windows acceptance are outstanding.

## Problem and objectives
Students must relate a spatial model to engineering drawings without perspective distortion. Manual construction demands accurate orientation, hidden-feature reasoning, alignment and scale. The project aims to import valid single solids, generate visible and hidden engineering geometry automatically, display four consistent views in first or third angle, provide actual measurements, export A4 drawings and teach projection mathematics interactively.

## Literature and alternatives
FreeCAD TechDraw already performs CAD projection and remains the native fallback. OpenSCAD provides procedural modeling and projection but is not the selected STEP/B-rep hidden-line backend. Open CASCADE supplies geometry-based HLR; using mesh silhouettes or depth-buffer visibility alone would not replace engineering HLR. CadQuery provides reproducible solid construction and STEP interoperability. WebGL is used only for the separate tessellated spatial preview. The contribution is the combination of independent CAD-to-sheet workflow, analytical verification, transparent measurement/readback and original interactive learning tools. No claim that automatic projection itself is novel.

## Methodology
Trusted STEP → topology admission → OCCT B-rep and HLR → visible/hidden interval normalization → scale and first/third-angle A4 layout → SVG/PDF serialization → XML geometric readback and PDF structural parsing. A separate tessellation feeds the 3D preview. Browser calls loopback FastAPI using local request token; CAD runs in disposable worker process. See ARCHITECTURE.md for workflow diagram and implementation contracts.

## Mathematics
For outward observer normal n and horizontal/vertical unit vectors u,v with u×v=n, local coordinates are (p·u,p·v). Default front (x,z), top (x,y), right (y,z), left (−y,z). First angle puts top below and right-side view left; third angle reverses positions. Sheet lengths = common scale × model lengths. For educational reference cube, initial plane depth is min(p·n)−10 in first angle and max(p·n)+10 in third angle. The animation interpolates these projected panels toward mathematically verified sheet positions, not a physical folding model. Visible and concealed boundaries are obtained from actual HLR rather than these schematic coordinates.

## Results and verification
Genuine CAD operations were executed without FreeCAD on the Linux host. All 17 reference sources were generated, exported and reimported as valid single solids, checked against analytical extents and volume, and produced four-view SVG/PDF drawings. All 17 PDFs were rendered using Poppler; contact sheet and original vector files are in evidence/rc1. OF-S04 measures 60×40×30 mm and volume 72000−2560π = 63957.522807 mm³. OF-S09 measures 48×32×28 mm and volume 41688 mm³. Complete simple-outline oracles and selected feature checks passed; complex fixture completeness is not certified. Twenty Python test methods (including original eight), ten JS host methods, 18 bounded HTTP checks, and the frozen native 141-test suite with and without optional packages passed. Full HTTP traversal was incomplete within the tool execution budget. Actual browser rendering blocked by administrator; no experimental UI screenshot claimed. Windows and physical print scale are pending.

## Limitations and future scope
Supported output is lines and circular arcs/full circles, not general ellipses/splines; trusted STEP only. No hard resource sandbox. Actual Windows, browser, accessibility and printing acceptance are required. Future work: robust ellipse/spline HLR/export, further arbitrary-model validation, transparent viewport and independent platform certification. Do not expand before academic fallback is reliable.

## References
- Open CASCADE Technology Modeling Algorithms and HLR documentation: https://dev.opencascade.org/doc/overview/html/
- CadQuery documentation: https://cadquery.readthedocs.io/
- FreeCAD TechDraw documentation: https://wiki.freecad.org/TechDraw_Workbench
- SVG specification: https://www.w3.org/TR/SVG2/
- ReportLab User Guide: https://docs.reportlab.com/
- Original OF-M00-R1 and RC4-R1 independent engineering contracts retained in baseline/.

Team contributions: fill the template in DEMO-VIVA.md with actual individual work. Faculty rubric, experimental performance and contributions have not been invented.
