# Academic1 — RVCE CAEG model library

This is a separate model-library candidate based on frozen RC2-UX1. No visual redesign, new workspace, CAD algorithm, numerical tolerance, STEP admission rule, serializer, security control, or runtime dependency change was made. All 17 original models remain available, joined by 21 genuinely generated educational reconstructions.

## Open the application

Extract the Academic1 archive into a separate folder. Keep UX1 unchanged. Install with `SETUP.cmd` (Python 3.13 x86-64; internet required to install the pinned packages), run `START.cmd`, then open `http://127.0.0.1:8765`. Keep the server console open. After setup, runtime is local and intended to be offline. Stop with Ctrl+C.

In Model Library, select one of the three RVCE categories or search for `ISO_4`, `RV-ISO-04`, `ORTH_5`, a component name, or a feature. Each new card includes the source figure, educational reconstruction status, actual design extents, original CAD-derived thumbnail, and load action. Choosing an RVCE model sets its recommended front observer and Auto scale so a previous large explicit scale does not block the new drawing. You can then change front observer, scale and convention as before. Large table and stair models may use substantially reduced A4 scales; this is physical drawing scale, not a change to model dimensions. The header, navigation, compact/focus controls, split panels, lab and other interactions are the existing UX1 implementation.

## Suggested academic demo

1. RV-ISO-04: two slotted plates, mounting holes, visible versus hidden features.
2. RV-ISO-07: shaft sleeve and three bore axes; rotate the genuine model.
3. RV-ORTH-05: cube frame with three equivalent orthogonal projections.
4. RV-EX-02: inclined faces and T-shaped surface; compare projected outlines.
5. Export SVG/PDF and explain first-angle layout. The engineering renderer has not changed. Use Auto for large models. Manual dimension annotations are not generated automatically; add required principal dimensions in a suitable CAD/drawing workflow. The display-only Engineering Canvas extent overlay is not a dimensioned export.

The components are original parametric reconstructions from reference figures. Missing dimensions, fillets, transitions and ambiguous positions have been assumed, as authorized; they are not certified exact RVCE solutions or manufacturing specifications. No automatic reconstruction of arbitrary orthographic images is claimed. Every drawing comes from the genuine CAD solid, not from a manually traced reference image.

## Verification

Stop the service and run `VERIFY.cmd` for regression checks and quick HTTP verification; `VERIFY.cmd --all` traverses the expanded catalogue and is slower. `python -B tests/academic_api.py --all` from the activated project environment executes the targeted 21-model network suite. Browser verification remains outstanding; follow the original UX1 guide for screen fit and 125% zoom. Do not run historical evidence generators in the accepted extracted release: they are archived reproducibility tools and can overwrite old files/manifests. `scripts/academic_evidence.py` likewise regenerates educational STEP sources (timestamps may alter fingerprints); use a separate scratch copy if reconstructing.

Public hosting is deferred. The loopback service must not be exposed to the public internet. No cloud deployment or public repository has been created.
