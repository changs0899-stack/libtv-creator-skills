# LibTV homepage evidence

- Target: <https://liblib.tv/> (redirects to `https://www.liblib.tv/`).
- Captured 2026-12-04 (Singapore time), while signed out in an isolated browser.
- `homepage-static.html` is an anonymous HTTPS GET; its SHA-256 is `fa370153c02f0d8f20ed8d95b10e8deede7bf218b2ceea19029e95cbab350462`.
- `runtime-capture-2026-12-04/` contains clean-room visitor-visible captures at 1440, 1024, and 390 widths.
- `runtime-states-2026-12-04/` contains eight observed homepage interaction states (menu, public announcement, chat mode, prompt/tool/category states).

## Evidence boundaries

Static HTML findings are documented in `static-js-analysis.json`. Runtime capture preserved the public rendered experience; it did not inspect source bundles or backend requests. No account was signed into and no account-only, purchase, registration, or generation flow was entered. The evidence supports reproducing the signed-out public homepage and the states actually captured; it does not establish complete coverage of every public subpage, category dataset, authenticated feature, or backend behavior.
