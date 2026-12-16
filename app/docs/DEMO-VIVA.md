# Demonstration and viva

## Rehearsal sequence
Before faculty evaluation, complete Windows setup, real browser checks, actual drawing export and physical print measurement. Keep accepted Native Studio RC4-R1 and the separate registration patch available as fallback; test the patch on FreeCAD restart. Never claim unobserved Windows behavior.

1. Open Overview and explain the EL objective: independent local CAD-to-drawing automation.
2. In Model Library choose OF-S04. Inspect the genuine STEP source, rotate the WebGL tessellation, then explain it is not HLR.
3. Generate the four views; show the actual 16 mm circle and dashed concealed tangent boundaries. Switch first to third angle and explain relative placement.
4. Generate hidden-off then hidden-on with the same source, observer and scale; compare actual edge counts (not proof of all visibility).
5. Open Spatial Laboratory. Default point (22,16,28) → front (22,28), top (22,16), right (16,28), left (−16,28). Change convention, step through unfolding, use 1:2 scale simulator.
6. Open Engineering Canvas, focus Front, toggle display-only guides/extent overlays. Inspect actual model-space error and serialized SVG placement in Geometry Inspector.
7. Demonstrate OF-S09 asymmetric pocket and OF-G08 multi-feature fixture if time permits. Request SVG/PDF download, verify file on disk. Print at 100% if physical verification is required.
8. Guided Presentation Mode is available; complete the nine stages, including explicit hidden-off/on generations. If browser or backend fails, use the independently conditionally accepted native fallback; do not present static outputs as live generation.

## Viva questions and answers
| Question | Answer |
|---|---|
| What is orthographic projection? | Parallel projection onto a plane; coordinates along the observer normal are removed. |
| How do you project P=(x,y,z) from −Y? | Front is (x,z). |
| Why is the left view (−y,z)? | Right-handed local horizontal basis reverses with observer −X. |
| First-angle top placement? | Below the front; right-side view is left. |
| Third-angle top placement? | Above front; right-side view is right. |
| What is B-rep? | Boundary representation using topological vertices, edges, faces and shells linked to geometric curves/surfaces. |
| Why STEP rather than STL? | STEP can retain analytical B-rep geometry; STL contains triangles and does not preserve exact curve definitions. |
| What does HLR do? | Computes visible and concealed projected curves from CAD geometry. |
| Is the preview the HLR backend? | No, WebGL shows tessellated geometry; drawing HLR uses the B-rep kernel. |
| Why remove coincident hidden coverage? | A coincident visible boundary takes precedence; duplicated coverage should not create spurious dashed lines. |
| What is 1:2 for 60 mm? | 30 mm on paper. |
| Does viewport zoom change paper scale? | No. Display transform and engineering scale are separate. |
| How do you validate actual placement? | Parse emitted SVG, recover measured bounds and positions, normalize to model coordinates, compare coverage and alignment. |
| What is the through-hole volume? | 72000−2560π mm³ for OF-S04. |
| Why use an off-centre pocket? | It detects reflection, orientation and visibility errors that symmetric outlines cannot. |
| Why reject standalone vertex plus valid solid? | It is unsupported mixed topology; silently discarding it misrepresents the admitted model. |
| Does a PDF parser prove print scale? | No; page/content structure and physical print scale are distinct. |
| Can this process arbitrary ellipses/splines? | Not currently; unsupported classes fail explicitly. |
| Does the application require internet? | Initial dependency installation; runtime operates locally after setup. |
| What remains pending? | Actual Windows/browser verification, physical print scale and independent Web RC1 audit. |

## Team contribution template
| Member | Actual responsibility | Files/evidence | Demonstration section |
|---|---|---|---|
| [Name] | [Actual work] | [Evidence] | [Section] |
| [Name] | [Actual work] | [Evidence] | [Section] |
| [Name] | [Actual work] | [Evidence] | [Section] |
| [Name] | [Actual work] | [Evidence] | [Section] |
