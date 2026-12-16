# OF-WEB-AUD-002 — RC2 focused engineering correction

Status: Integrated academic release candidate; independent correction audit, Windows/browser and physical print acceptance pending. Authoritative RC1 SHA-256 daaf941e3f8251532ff977151693f3366ae919c896ea2514f0bbd700838bd963. Original RC1, M01, all Native Studio archives and OF-D021 patch remain unchanged. No new curve support, CAD kernel, UI functionality or dependency has been introduced.

| Finding | Implementation | Developer verification | Independent closure |
|---|---|---|---|
| OF-WEB-D004 | Exact ordered root inventory: paper, border, heading, DrawingContent, four view labels, rule, two footer labels. Strict tags, attributes, nested content, geometry groups and drawing primitives; no stylesheet, script, extra groups, transforms, masks, clip paths, overlays or XML directives. Original actual geometry coverage, measured placement and hidden/visible checks retained. RC1 historical footer accepted alongside RC2. | Genuine output and adversarial mutations; 17 frozen drawing readbacks and full CAD tests pass. | Pending |
| OF-WEB-D005 | Verify effective page boxes from the strict pypdf reader, finite numeric four-coordinate arrays, non-inverted boxes, zero-origin A4 MediaBox, identical effective A4 CropBox (within existing 0.01 mm page tolerance), and visible intersection. Rotation=0 and UserUnit=1 required. Existing vector stroke verification retained. | Valid native-generated PDF, equal and inherited page boxes, shifted, invalid and inverted boxes, invalid property types, rotation and UserUnit tests pass. | Pending |
| OF-WEB-D006 | Diagnostic subprocess invokes CPython with `-I -S` (no site initialization or PYTHONPATH), bounded 10-second test-only deadline, exit code 7 and stderr file/tail checked. Existing timeout/cancellation tests retained. Additional real-child regression records the actual process and checks exit, timeout and cancellation reaping after a ready-file handshake. | All tests pass on this host; environment-specific interpreter startup cannot be guaranteed. Production worker deadline remains 60 seconds; no production subprocess algorithm changes. | Pending |

## Actual RC2 verification

- Full Web Python suite: 40/40 (20 original methods, 20 added; only the diagnostic test body was adjusted).
- JavaScript suite: 10/10.
- Actual full network HTTP traversal: 35/35 checks, all 17 genuine CAD subprocess responses; includes admission, concurrency, same-source visibility/configuration and explicit scale-one upload. Server log ends with clean shutdown. The surrounding tool invocation initially timed out while the bounded runner was still active; its eventual complete check log and clean shutdown were inspected before packaging. No new network check is credited without that log.
- Genuine fresh STEP round trips and analytical checks across 17 fixtures, four observers and convention/scale/visibility variants exercised by the full Python suite.
- Frozen RC1 STEP/SVG/PDF readback under new RC2 verifier: 17/17. Original CAD and drawing bytes not regenerated or altered.
- Frozen Native Studio host suite: 141/141 both normal and no site packages; not proof of Web correctness.
- Python compilation and 3.13 grammar: 25/25. JS syntax: 6/6. SVG XML parse: 37/37.
- Browser smoke attempted; Chromium returned ERR_BLOCKED_BY_ADMINISTRATOR at loopback navigation. No UI screenshot or DOM/WebGL success claimed. Windows scripts reviewed, not executed. No RC2 physical print or general PDF feature/rendering certification; historical RC1 renders remain preserved.

## Scope and choices

Strict SVG grammar intentionally accepts only the deterministic serializer format, not general SVG. Page decoration/text slots are allowlisted; model heading is escaped by the serializer but this check is not independent proof of name or full source identity. The source footer permits no digest or the serializer's 16 lowercase hex characters. PDF structural check does not establish that arbitrary PDF painting operations correspond to all engineering geometry. Page boxes must match the serializer's zero-origin convention, even if a different origin could produce valid generic PDF. No tolerance change. The 10-second diagnostic budget is test-only and `-I -S` skips Python site startup; an excessively slow OS/interpreter could still fail the bounded test. All 17 frozen STEP sources, CAD/HLR implementation, analytical oracles, projection/layout math and nine workspaces are unchanged. Only runtime version labels change in the renderer/server/frontend; geometry.py retains its historic RC1 wording as part of byte preservation. Original RC1 documentation/evidence remains historical. The SETUP.cmd interpreter preflight now checks CPython target architecture/version, and the launch/verify failure text points to the new Windows recovery guide. No new packages or speculative visual changes.

Use the actual separately supplied OF-D021 archive (SHA-256 2a5a72570bbcfa0372cd4f1654b2b93e26e9a76e06211faf3100e31316b6ff1f) if native fallback registration is needed. Its native restart remains unverified here. Do not patch the frozen release archives.
