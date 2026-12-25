# Library Organizer — logo and icon

Colours match the app: ink `#1B2733`, brass `#C2913A`, paper `#F4F1EA`, steel `#8DA3B5`.
The mark is a shelf of books under a headphone band — audiobooks and ebooks — with
the last book leaning in as it's put in order.

| File | Use it for |
|---|---|
| `logo.svg` / `logo.png` | README header, blog, light backgrounds |
| `logo-dark.svg` / `logo-dark.png` | dark backgrounds |
| `icon.svg` | anywhere that takes SVG (scales to any size) |
| `icon-small.svg` | 16–32 px (simplified, no headphone band) |
| `icon-16` … `icon-1024.png` | favicons, app icons, GitHub social preview |
| `icon.ico` | Windows shortcut / taskbar icon (16–256 px inside) |

## Putting it in the repo

1. Copy this `branding` folder into `docs/` (so `docs/branding/...`).
2. **README header** — replace the `# Library Organizer` line with:
   ```markdown
   <p align="center"><img src="docs/branding/logo.png" alt="Library Organizer" width="560"></p>
   ```
   (keep the badges right below it).
3. **Browser tab icon** — copy `icon-32.png` and `icon-192.png` into
   `docker/static/` and `windows/static/`, then in both `templates/index.html`
   files add inside `<head>`:
   ```html
   <link rel="icon" type="image/png" sizes="32x32" href="/static/icon-32.png">
   <link rel="apple-touch-icon" href="/static/icon-192.png">
   ```
   (Flask serves the `static/` folder automatically.)
4. **Windows shortcut** — right-click the `LibraryOrganizer.pyw` shortcut →
   Properties → Change Icon → pick `icon.ico`.
5. **GitHub social preview** — repo Settings → General → Social preview →
   upload `logo.png`.
