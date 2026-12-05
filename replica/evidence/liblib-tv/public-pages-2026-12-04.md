# Anonymous public page inventory — 2026-12-04

Pages were read from their public, signed-out view. No login, registration, purchase, campaign submission, plugin installation, or desktop download was performed.

| Public page | Address | Observed content |
| --- | --- | --- |
| Activity / challenges | <https://www.liblib.tv/activity> | 20 campaign entries, status labels, descriptions and cover images |
| Academy | <https://www.liblib.tv/academy> | Course square, paid course summary (¥39 starting price), tutorial cards and “My Courses” tab |
| Plugin | <https://www.liblib.tv/plugin> | Agent choices, installation instructions, account-authorization step, plugin capability examples |
| Desktop | <https://www.liblib.tv/desktop> | Product introduction and five areas: inspiration search, local/NAS assets, software control, local model, smart editing |
| 3D-BOX | <https://kol.liblib.tv/3d-box> | Public scene workspace shell, aspect ratio and generate controls, “My 3D-BOX” login gate |
| Feature updates | <https://www.liblib.tv/feature-updates> | Empty state: no update records |
| Homepage | <https://www.liblib.tv/> | Home, responsive states and eight captured menu/dialog/category states; see runtime capture folders |

## Local implementation boundary

The public pages are available at local paths /activity, /activity/{id} (20 detail routes), /academy, /plugin, /desktop, /3d-box, and /feature-updates; /mobile is represented from the homepage announcement and public copy. The 20 campaign detail pages were checked signed out; 11 completed campaigns expose winner lists totaling 295 public work records. Local detail pages include the observed campaign metadata and available winner cards. Buttons that would purchase, register, log in, connect an account, or generate content stop at a local authorization notice. Full campaign rules, tutorial article bodies, complete community pagination, and real desktop downloads remain open items.

On 2026-12-05, the nested route `/activity/72` was opened in headless Chrome. The root asset base was checked, the rendered page showed the campaign heading and all 25 winner cards, and a screenshot was saved at `libtv-replica/local-event-detail-verified.png`.

### Asset notes

- libtv-replica/assets/campaign-01.webp–campaign-20.webp are reduced public challenge-card images.
- libtv-replica/assets/tutorial-01.webp–tutorial-15.webp are reduced public academy tutorial thumbnails.
- libtv-replica/assets/desktop-01.webp–desktop-05.webp are public desktop feature thumbnails.
