# Mat Dalgleish — Image Gallery

A deliberately quiet, static image gallery for GitHub Pages. It uses no framework, cookies, analytics, adverts, external fonts, or third-party scripts.

## Add an artwork

1. Keep your master file outside the published site (for example, in `originals/`, which is Git-ignored).
2. Run `python3 import_artworks.py originals/your-artwork.png` (JPEG, PNG, and WebP are accepted). The one-time dependency is Pillow: `python3 -m pip install --user Pillow`.
3. Edit the new entry in `artworks.json`. Replace the temporary filename title and `TODO: Add descriptive alt text.`, and optionally set date, description, and category.
4. Review the generated WebP files under `images/display/` and `images/thumbnails/`, then commit and push.

The import script never alters source images. It produces 600px thumbnails and display images limited to 3500px on their longest side, without upscaling. It prints original and generated sizes, uses safe URL filenames, and reports unsupported or unreadable files clearly.

## Publish with GitHub Pages

The site works from a project URL such as `https://maetyu-d.github.io/gallery/`: all paths are relative. In the repository settings, choose **Pages → Deploy from a branch → main / (root)**.

## Custom domain

Before enabling `gallery.matd.space` in GitHub Pages, add this DNS record at the DNS provider for `matd.space`:

| Type | Name | Target |
| --- | --- | --- |
| CNAME | `gallery` | `maetyu-d.github.io` |

Then enter `gallery.matd.space` under **Settings → Pages → Custom domain** and wait for DNS verification. GitHub will create/update the `CNAME` file when the domain is saved; do not enable “Enforce HTTPS” until verification finishes.
