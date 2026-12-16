# RC2-UX1 — Scoped presentation correction report

Baseline: ORTHOFORGE-2.0-WEB-STUDIO-RC2.zip, SHA-256 f850befa0ffc433eb18ea4eaee9610b7f639382dbb88ff85647006204e6ff422, OF-WEB-AUD-003 conditional acceptance. UX1 is not independently accepted. RC2 and earlier archives are immutable fallback artifacts.

## Implemented scope

| Area | Implementation | Evidence boundary |
|---|---|---|
| Shell | viewport-bound desktop header/sidebar/workspace/footer, compact and focus modes, local scrolling and short/narrow fallback | source and host control checks |
| Studio | split ratio, pointer and keyboard divider, maximize/restore, sticky generation title, compact status/measurement strip | state and mocked handler checks |
| Visual sizing | remaining-height mesh and paper, resize observer, aspect-preserving fit and DPR-capped backing resolution | host math checks, real rendering pending |
| Laboratory | five accessible tabs, existing nodes retained, main visual and playback, scale tab | host tab and existing math checks |
| Other workspaces | compact overview, scrollable desktop model grid, inspector tabs, canvas fit, export preview, challenge panel and fullscreen guide | source structure, browser acceptance pending |
| Identity | Midnight #0B1420, Titanium Slate #203246 and Warm Amber #F5B942 preserved; compact spacing rather than global font-size reduction | original palette checks |

`frontend/workstation.css` layers scoped responsive rules over the preserved RC2 base stylesheet. `workstation.js` owns only view presentation state. `app.js` adds view binding, current-only export/inspection UI and status; generation, request admission, source identity, lifecycle, guided and export download logic remain unchanged. `viewport.js` reuses the original rendering shader, mesh, depth test, camera basis and draw call; screen resolution/aspect calculations were factored into the presentation helper and keyboard pan added. `lab.js`, `learning.js`, `sheet.js` and the backend are byte-identical. All engineering modules, fixtures, original test files, dependencies and existing evidence are preserved. The backend and exported drawing headers intentionally remain RC2; changing engineering serializers is unauthorized. `VERIFY.cmd` adds the optional new Node host tests; no mandatory dependency introduced.

## Actual execution

- Original Python: 40/40 tests; includes all genuine CAD/geometry/export and security regression methods.
- Original JavaScript: 10/10 methods. New JavaScript: 13/13 methods (11 pure state/math tests and 2 mocked control-handler tests). Combined: 23/23. These are not browser DOM/layout acceptance.
- Full real loopback HTTP traversal: 35/35; all 17 workers and shutdown verified. Three additional static GETs for UX1 CSS/JS/app module passed during the browser probe.
- Frozen STEP reimport, HLR and original SVG/PDF readback: 17/17. No frozen drawing files regenerated.
- Source: Python compilation and Python 3.11 grammar 26/26; JS syntax 8/8; SVG XML parsing 37/37; 115 unique HTML IDs, all 95 literal JS ID references resolved, all nine workspace routes present.
- Browser: actual Chromium startup and loopback service startup succeeded; Page.goto returned ERR_BLOCKED_BY_ADMINISTRATOR. Server terminated cleanly. No browser screenshots or measured viewport/overlap results are claimed.
- Windows: unexecuted. Actual browser zoom, WebGL rendering, keyboard accessibility with assistive technology, fullscreen behavior and physical print remain open.

The desktop breakpoint is 1000×600 CSS px. Long content remains accessible by contained scroll; short/narrow viewports use normal flow. This is a presentation decision, not measured acceptance. The optional browser test supplies viewport and state checks and an approximate smaller CSS viewport test for 125%; genuine browser zoom is manual. Source-level checks and mocked controls cannot establish that the primary desktop workflow fits every target display. See UX1-USER-GUIDE.md for the actual acceptance matrix and fallback.
