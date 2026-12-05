# LibTV anonymous feature audit — 2026-12-05

Inspected the signed-out routes and public page payloads. No login, purchase, registration, campaign submission, plugin installation, file download, or generation service was invoked.

## Activity pages

- Source pages: [activity list](https://www.liblib.tv/activity) and [activity detail example](https://www.liblib.tv/activity/62).
- Parsed all 20 local detail IDs from signed-out HTML payloads: `50, 51, 52, 53, 55, 56, 59, 60, 61, 62, 67, 68, 72, 73, 74, 75, 76, 77, 78, 79`.
- Status mapping verified against each page payload: `1=预报名`, `2=进行中`, `3=评审中`, `4=已颁奖`. Activity 62 had a stale local list status (`评审中`) while the detail payload was already status 4 and had 39 award records; the local list was corrected to `已颁奖`.
- Start/end dates in local activity metadata agree with the source millisecond timestamps for all 20 IDs.
- Award payloads contain 295 public work records across 11 events. Activity details expose longer markdown descriptions, rules and/or outbound documents in their public payloads; local details currently include only the short card summary and awards.

## Academy

- Source page: [LibTV Academy](https://www.liblib.tv/academy).
- Anonymous page contains 15 tutorial cards, course information and tabs for “课程广场”, “我的课程” and “亮点功能”. It also includes a tutorial search control.
- All 15 article bodies are now confirmed public via `https://api.liblib.tv/api/course/v1/academy/articles/{articleId}` (`code=0`); local `/academy/article/{id}` routes now render them, and Academy cards link to those routes. The local category/filter/search controls remain incomplete. The earlier observation that the buttons had no click handler is resolved by this update.
- The “我的课程” tab and purchase button remain authorization gates.

## Local checks

- All public local routes previously checked return HTTP 200, including all 20 `/activity/{id}` detail routes.
- `node --check app.js` and `node --check activity-awards.js` pass after the activity status correction.
- Static asset scan across `index.html`, `app.js`, and `styles.css` found 43 referenced local image paths and no missing files.
- A 390×844 screenshot was captured for `/academy` at `libtv-replica/preview-academy-mobile-check.png`. Narrow-screen visual comparison against the live Academy page is still open; this screenshot alone does not establish pixel parity.
- Additional 390×844 screenshots were captured for `/activity`, `/plugin` and `/3d-box`. The activity cards and 3D-BOX form stack vertically; the plugin hero heading is cropped at the right viewport edge. The fixed newcomer-red-packet overlay covers content near the lower-right corner on the Academy and activity screenshots.

## Remaining public inspection

1. Open each Academy tutorial card on the live signed-out site and record whether it opens an article, a modal, or an authorization gate; capture the resulting route/title/body state where public.
2. Record the text sections and outbound links from the 20 public campaign descriptions, then add the public content locally with appropriate source links.
3. Compare each homepage showcase category against live data, item counts, ordering, search, load-more behavior, work details, and author pages.
4. Fix the observed narrow plugin heading crop and decide whether to reposition or dismiss the red-packet overlay at small widths; compare mobile and tablet layouts against live screenshots for all public routes.
