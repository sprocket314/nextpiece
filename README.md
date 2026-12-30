# Next Piece

Source of [nextpiece.co.uk](https://nextpiece.co.uk/), a blog about mechanical puzzle design.
Hugo + the Blowfish theme, deployed to GitHub Pages by GitHub Actions on every push to `main`.
Decisions and the original brief: [HANDOVER.md](HANDOVER.md).

## First-time setup

```bash
brew install hugo
git clone --recurse-submodules https://github.com/sprocket314/nextpiece.git
```

The theme is a Git submodule (`themes/blowfish`). If you cloned without
`--recurse-submodules`, run `git submodule update --init`.

## Write a post

Each post is a folder (a page bundle) holding `index.md` and its images:

```bash
hugo new content --kind puzzle posts/my-puzzle-name
```

That creates `content/posts/my-puzzle-name/index.md` from `archetypes/puzzle/index.md`, with
every front matter field explained. Then:

1. Fill in the front matter. `designers`, `puzzle_types` and `tags` are lists and become
   clickable pages; blank fields are hidden from the facts box.
2. Put the images in the same folder. Name the cover `cover.jpg`. It is the hero image, the card
   thumbnail, the Instagram picture and the picture shown when the link is shared. The share
   picture only follows the file name (it must contain `cover`, `featured` or `thumbnail`), not
   `featureimage`, so a cover with any other name shares the generic social card.
3. Write. Plain Markdown images work: `![alt text](photo.jpg "Optional caption")`.
4. Set `draft: false` when it is ready.

Use JPEG for photos, about 2000 px on the long side. Hugo makes the smaller WebP copies, so
don't pre-shrink them. Keep every file under ~5 MB; the build warns about bigger ones.

For a post that isn't about one puzzle, `hugo new content posts/my-post/index.md` gives a
short front matter.

## Shortcodes

**Puzzle facts box**, built from the front matter:

```
{{< puzzle-facts >}}
```

**Photo gallery**, one file per line, `|` then an optional caption. A misspelt file name stops
the build, so mistakes never go live:

```
{{< photos >}}
pieces.jpg    | All six pieces
assembled.jpg | Assembled
{{< /photos >}}
```

Add `cols="2"` or `cols="4"` (default 3), or show every file in a subfolder with
`{{< photos match="gallery/*" >}}{{< /photos >}}`.

**Disassembly sequence**, numbered steps. Each line is an image, a GIF or a short `.mp4`
(videos loop silently like a GIF at a fraction of the size):

```
{{< disassembly >}}
step-1.jpg     | Slide the key piece up two units
step-2.jpg     | The two halves separate
take-apart.mp4 | The whole sequence
{{< /disassembly >}}
```

**3D model** viewer. Its script loads only on pages that use it:

```
{{< model src="pieces.glb" poster="cover.jpg" caption="The six pieces" >}}
```

Options: `alt="..."` (description for screen readers), `rotate="false"` (no auto-spin).
Anything in the viewer can be downloaded by visitors, so only publish geometry you are happy
to share.

## STL to GLB for the 3D viewer

Export one STL per piece from OpenSCAD, in assembled position, then:

```bash
uv run tools/stl2glb.py a.stl b.stl c.stl -o content/posts/my-puzzle/pieces.glb
```

Each piece gets its own colour, by default from the PLA filaments in stock (Red, Cyan,
Yellow, Bambu Green, Orange, Purple, ...). Options:

- `--explode 3.5` pushes the pieces out from the centre (1.0 = assembled)
- `--row` lays them side by side
- `--colors "#C12E1F,#0086D6"` picks the colours
- `--smooth` for curved parts (the default flat shading keeps blocky pieces crisp)

`uv` installs the script's dependencies (trimesh, numpy) on first run. Blocky puzzle pieces
come out at a few tens of KB. If a model passes 5 MB, lower `$fn` in OpenSCAD.

## Burr Atlas

`/atlas/` is an interactive index of every interlocking puzzle on
[puzzlewillbeplayed.com](https://puzzlewillbeplayed.com/) (Ishino Keiichiro), classified by piece type.
Published with his permission (email of 2026-11-10).
It is a standalone page, outside the theme's layout:

- data: `content/atlas/data.json` and `pieces.json`, inlined into the page at build time
- assembled images: `content/atlas/shapes.png` (Ishino's renders in one sprite, indexed by
  `shapes_index.json`); Hugo serves it as WebP (about 1.9 MB)
- page: `layouts/atlas/single.html`, with `assets/atlas/atlas.css` and `atlas.js`

To refresh the data after a new crawl in `~/claude/burr_design/catalogue`:

```bash
python3 tools/build_atlas.py
```

Then preview and commit. Pieces are drawn from the polycube codes and from the decoded stick and
board notch codes (decoders, checks and code formats: `burr_design/src/stickcodes.py`,
`burr_design/TAXONOMY.md`); the assembled images are
Ishino's renders; every puzzle links to its page on his site. To take the atlas down, delete `content/atlas/` and its entry in
`config/_default/menus.en.toml`.

## PMT

The **PMT** menu item opens the PMT app at https://pmt.nextpiece.co.uk/ (owner's decision,
2026-11-25); its "How it works" guide lives there. `/pmt/` only forwards old links to the app
(`content/pmt/`, `layouts/pmt/single.html`), keeping the share picture
`static/img/social-card-pmt.png` for link previews.

## Hitomagari

The **Hitomagari** menu item opens the owner's logic puzzle at https://hitomagari.nextpiece.co.uk/, an app of
its own in the private repo `sprocket314/hitomagari` (owner's decision, 2026-12-30).

## Comments and analytics

- **Comments** use [giscus](https://giscus.app/): each post's thread is a GitHub Discussion in
  the repo's *Announcements* category. Switch them on or off with `showComments` in
  `config/_default/params.toml` (`[article]`), or per post with `showComments: false` in its
  front matter. Moderate them in the repo's Discussions tab.
- **Analytics** use [GoatCounter](https://www.goatcounter.com/): no cookies, no personal data.
  Set `goatcounter = "CODE"` in `params.toml`; only production builds count visits.

## Instagram

Each deploy posts new blog posts to Instagram on its own: the cover image (as JPEG, cropped
into Instagram's 4:5 to 1.91:1 range if needed) and a caption made of the title, the summary,
"Read the full post on nextpiece.co.uk (link in bio)" and hashtags from the post's tags and
puzzle types plus `[instagram] hashtags` in `params.toml`.

- **Skip a post:** `instagram: false` in its front matter. **Own caption:** `instagram_caption:`.
- **Own picture:** `instagram_image: "instagram.jpg"`, a file in the post's folder, instead of the cover. Make it
  1080x1350: a landscape cover loses its sides in the profile grid, which shows the middle 3:4. Leave the top 97 px
  free for the address band.
- **Address on the picture:** `overlay = "nextpiece.co.uk"` under `[instagram]` in `params.toml`
  writes the site's address in white on a darkened band across the top of every Instagram
  picture (font: `assets/fonts/DejaVuSans-Bold.ttf`, free licence alongside). The blog's own
  images are untouched. Comment it out for clean pictures.
- **Already posted** posts are listed in `data/instagram_posted.json` (the workflow commits it),
  so re-runs never post twice. Delete a post's entry there to post it again.
- **At most 2 posts per deploy**; any others go out with the next one.
- **No token, no posting:** without the `IG_ACCESS_TOKEN` secret the step only logs what it
  would post.
- **Preview a caption locally:** `hugo && python3 tools/instagram_post.py --feed public/instagram.json --dry-run`

### Posts that aren't blog posts

For anything else, such as new puzzles launching in a shop, use the **Post to Instagram** workflow
(`instagram-manual.yml`). A post is a folder under `instagram/`:

```bash
uv run tools/instagram_slides.py -o instagram/2026-11-27-nyd-launch --collage \
    foxtrot.jpg=Foxtrot fishbone.jpg=Fishbone plotter.jpg:pad=Plotter pallet.jpg=Pallet
```

That writes `01.jpg` (a grid of all the photos), then one 1080x1350 picture per photo, each with
the site's address across the top and the name across the bottom. Per photo, `:pad` keeps the
whole photo by extending its own edges, `:top`/`:bottom`/`:left`/`:right` crop keeping that side;
the default crops when that loses at most 12%. `--collage-top "Black Friday Sale!"` and
`--collage-bottom "Get my new puzzles!"` write lines across the collage (the top one replaces the
address there). Then add `caption.txt` (posted as written; links
are not clickable on Instagram) and optionally `alt.txt` (one line per picture), commit and push.
Pushes that only change `instagram/` don't redeploy the site.

**A Reel** is a folder holding one MP4 instead of pictures, plus `caption.txt` and optionally
`cover.jpg`, the picture shown in the profile grid. The grid crops it to the middle 3:4, so keep text away
from its top and bottom eighth. Use 9:16 (1080x1920), H.264 with AAC at 48 kHz and 128 kbps, 3 s to
15 min. Keep the file **under 5 MB** like everything in this repo: a two-pass encode at about 1.15 Mbit/s
holds 30 s at 1080x1920. Raw GitHub serves MP4 as `application/octet-stream`, so the workflow has
Instagram fetch the video and cover from jsDelivr's copy of the same commit
(`cdn.jsdelivr.net/gh/sprocket314/nextpiece@<sha>/...`), which serves `video/mp4`. Instagram has no
alt text for Reels. The check run builds the Reel, so it also proves that Instagram can fetch and
process the video.

Run it from the Actions tab (Post to Instagram > Run workflow) or:

```bash
GH_TOKEN=$(gh auth token --user sprocket314) gh workflow run instagram-manual.yml -R sprocket314/nextpiece -f folder=instagram/2026-11-27-nyd-launch
```

Unticked `publish` (the default) only checks that Instagram can fetch the pictures and build the
post; add `-f publish=true` to post it. The run then commits `posted.json` (the post's link) to
the folder, and a folder with `posted.json` is never posted again. Check a folder locally with
`python3 tools/instagram_manual.py instagram/<folder> --base-url x` (no token: no posting).

How it connects (set up 2026-11-10): Instagram's official API through the Meta app **Next Piece**
(App ID 1870910057407932, business portfolio *Next Piece*), use case *Manage messaging & content on
Instagram*, **API setup with Unified login**. The token was generated there for the Instagram
account and is a business *system-user* token that works on `graph.facebook.com` and does not need
renewing. [Meta reports; checked twice a month] The Instagram account needs to be a Creator or
Business account.

| Setting | What it is |
|---|---|
| `IG_ACCESS_TOKEN` (secret) | The token from Meta App Dashboard > Use cases > Customize > API setup with Unified login > Generate access tokens > Generate token |
| `IG_USER_ID` (variable) | The Instagram account ID shown there under the username (17841447993083707) |
| `SECRETS_PAT` (secret, optional) | Only for 60-day Instagram Login tokens: fine-grained GitHub token for this repo with *Secrets: read and write*, used to renew them |

- **Check Instagram token** (`instagram-token.yml`) runs on the 1st and 15th: it confirms the token
  still reaches the account (and renews 60-day tokens). If it fails, GitHub emails you; make a new
  token in the dashboard and run `GH_TOKEN=$(gh auth token --user sprocket314) gh secret set IG_ACCESS_TOKEN -R sprocket314/nextpiece`.
- **Check Instagram token (manual)** (`instagram-check.yml`, Actions tab > Run workflow) prints which
  account the token reaches, its permissions and quota, and creates an unpublished test container.
- Turn off ad blockers in the Meta dashboard: they hide its token buttons.

## Preview locally

```bash
hugo server --buildDrafts --buildFuture
```

Open http://localhost:1313. Drafts show up locally but are never published. So do posts dated in
the future: set `date` to the release day while writing, and the live site leaves the post out
until a deploy after that time. The page reloads as you save.

## Publish

```bash
git add -A
git commit -m "New post: my puzzle name"
git push
```

The **Deploy Hugo site to Pages** workflow (Actions tab) builds and deploys in about a minute.
If it fails, the log of its "Build with Hugo" step names the file and line.

## Maintenance

- **Hugo version.** CI pins `HUGO_VERSION` in `.github/workflows/hugo.yml` to the newest
  version the theme supports (see `[module.hugoVersion]` in `themes/blowfish/config.toml`).
  A newer local Hugo usually works but prints a compatibility warning. For build checks, a
  copy of the CI version lives in the gitignored `inbox/tools/hugo-0.167.0/hugo` (the extended
  macOS build, unpacked from the release's `.pkg` after checking its SHA-256).
- **Update the theme.** Pick a release tag, then build and check before pushing:

  ```bash
  cd themes/blowfish && git fetch --depth 1 origin tag v3.10.0 && git checkout v3.10.0 && cd ../..
  hugo server
  git add themes/blowfish && git commit -m "Update Blowfish to v3.10.0"
  ```

  Raise `HUGO_VERSION` to match the new theme's supported range in the same commit.
- **Site settings** live in `config/_default/`: `hugo.toml` (URL, taxonomies, image quality),
  `params.toml` (theme options), `languages.en.toml` (title, tagline, description),
  `menus.en.toml` (header and footer links).
- **Never edit `themes/blowfish/`.** Site files in `layouts/`, `assets/` and `config/`
  take precedence over the theme's.

## What is custom

| File | Purpose |
|---|---|
| `layouts/_default/_markup/render-image.html` | Markdown images become resized, lazy-loaded WebP |
| `layouts/partials/np/` | Shared image and line-parsing helpers |
| `layouts/shortcodes/` | `photos`, `disassembly`, `puzzle-facts`, `model` |
| `layouts/partials/extend-head-uncached.html` | Loads the 3D viewer script on pages that use it |
| `assets/css/custom.css` | Styles for the shortcodes |
| `assets/vendor/model-viewer/` | Self-hosted `<model-viewer>` 4.4.0 |
| `static/img/social-card-frankenburr.png` | Share image for pages without a cover (set by `images` in `params.toml`, so previews show it large): the Frankenburr from the SEPP flyer on its navy, with name, tagline and address (1200x630) |
| `tools/stl2glb.py` | STL pieces to one coloured GLB |
| `layouts/partials/comments.html` | giscus comments, via Blowfish's comments hook |
| `layouts/partials/series/series_base.html` | Series box: just the series name, each post labelled by its `series_label` (month and year, e.g. "October 2025"; "Part N" if missing), without Blowfish's "This article is part of a series." and "This Article" (re-check against the theme's copy when updating Blowfish) |
| `layouts/partials/extend-head.html` | GoatCounter analytics script (production only) |
| `layouts/atlas/single.html`, `assets/atlas/` | The Burr Atlas page |
| `tools/build_atlas.py` | Copies the atlas data in from `burr_design/catalogue` |
| `layouts/pmt/single.html` | `/pmt/`: forwards old links to the PMT app |
| `static/img/social-card-pmt.png` | Share picture for `/pmt/` links (1200x630) |
| `layouts/index.instagram.json` | `/instagram.json`: posts with Instagram-ready covers, address band on top |
| `assets/fonts/` | DejaVu Sans Bold (free licence) for the Instagram address band |
| `tools/instagram_post.py` | Posts new blog posts to Instagram after each deploy |
| `tools/instagram_slides.py`, `tools/instagram_manual.py`, `.github/workflows/instagram-manual.yml` | Instagram posts that aren't blog posts: pictures, then posting (manual workflow), from folders in `instagram/`; a folder with an MP4 posts as a Reel |
| `.github/workflows/instagram-token.yml` | Checks the Instagram token twice a month (renews 60-day ones) |
| `.github/workflows/instagram-check.yml` | Manual token diagnosis with an unpublished test post |
| `assets/icons/makerworld.svg` | Generic cube icon for the MakerWorld profile link (Blowfish has none) |
| `assets/icons/puzzbuzz.svg` | Generic puzzle-piece icon for the puzz.buzz collection link (Blowfish has none) |
