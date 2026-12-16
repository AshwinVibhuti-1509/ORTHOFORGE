# Independent auditor fixtures — OF-AUD-003
All coordinates are model millimetres. Default observer -Y; front (x,z), top (x,y), right (y,z), left (-y,z). A box of dimensions W,D,H gives extents W×H, W×D, D×H respectively (both side views D×H). Origins and feature coordinates come directly from the supplied constructive definitions, not from FreeCAD output. G-series are independent of S-series, which retain their existing specifications.

| ID | W,D,H | Analytical volume mm³ | Applicable analytical feature coordinates | Oracle coverage |
|---|---|---|---|---|
| G01 | 100,60,40 | 240000 | Four rectangular outlines; no internal edges in either visibility class | Complete |
| G02 | 100,60,40 | 120000+48000=168000 | Front step at x=40, z=20..40; top x=40, y=0..60; right visible z=20, left hidden z=20 | Complete |
| G03 | 100,60,30 | (6000−2400)30=108000 | Top polygon (0,0),(100,0),(100,20),(40,20),(40,60),(0,60); front hidden x=40; right visible y=20, left hidden −y=−20; vertical extent 0..30 | Complete |
| G04 | 100,60,40 | 240000−4000π | Top visible circle (50,30), r=10; front hidden x=40,60; right hidden y=20,40; left −40,−20; z=0..40 | Selected features |
| G05 | 100,60,40 | 240000−1200π | Same circle/tangent coordinates as G04, but z=28..40; hidden bottom horizontal at z=28 spanning bore diameter in each elevation | Selected features |
| G06 | 50,50,70 | 43750π | Top circle (25,25), r=25; front/right/left rectangular silhouettes; no extra internal geometry with seams disabled | Complete |
| G07 | 100,60,60 | 100(20+60)/2×60=240000 | Front quadrilateral (0,0),(100,0),(100,60),(0,20); top rectangle; right hidden and left visible horizontal z=20 | Complete |
| G08 | 100,60,40 | 168000−2560π−2400 = 165600−2560π | Top circle (20,30), r=8; recess rectangle x=60..80,y=10..25; front hole tangents x=12,28 z=0..40; recess bottom z=12, sides x=60,80 z=12..20 | Selected features |

Complete coverage means the listed fixture's four-view expected edge sets are tested in both directions for lines and circles, at the accepted 0.01 mm model tolerance, assuming configured seam/smooth/iso edges are excluded. Selected feature oracles do not certify the absence of all additional geometry. Native execution must confirm HLR classification and representation; no STEP generation or native results have been fabricated. Full geometry requirements for arbitrary CAD inputs remain subject to native and independent acceptance.
