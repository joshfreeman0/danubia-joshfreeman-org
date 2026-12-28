# danubia.joshfreeman.org

Danubia is the Diamond’s eastern administrative city: a shared administration for Europe on the Austria–Slovakia–Hungary Danube tri-border. This is shared administration, not conquest or annexation.

This repository is the home of the Danubia presentation, parliament map, PDFs, and related assets. Visiting [https://danubia.joshfreeman.org](https://danubia.joshfreeman.org) opens the Danubia slides.

## GitHub Pages

Publish this site with GitHub Pages from the **root of `main`**, as plain static files:

1. Settings → Pages
2. Source: Deploy from a branch
3. Branch: `main` / `/ (root)`
4. Custom domain: `danubia.joshfreeman.org`

`CNAME` contains `danubia.joshfreeman.org`. `.nojekyll` keeps GitHub Pages from running Jekyll on these files.

The canonical, Open Graph, Twitter, and share-link URLs use `https://danubia.joshfreeman.org`. The existing `assets/og-danubia-v2.jpg` image is the 1200×630 link preview.

## Link mapping

The source pages lived at `https://joshfreeman.org/danubia/`. After a sync, this copy rewrites those assumptions:

| Original | This site |
| --- | --- |
| `/` Home | `https://joshfreeman.org/` |
| `/us/` Diamond buttons and Diamond page links | `https://diamond.joshfreeman.org` |
| `/danubia/` | `/` |
| `/danubia/parliament/` | `/parliament/` |
| `/vr/`, `/map/`, `/magdeburg/`, `/nordia/`, `/governance/` | the same paths on `https://joshfreeman.org/` |
| Walk in 3D / WebXR | unchanged, still `https://vr.joshfreeman.org/` |
| Site search | local `search.js`, index loaded from `https://joshfreeman.org/search-index.json` |

## Re-sync from the main site

The presentation still lives in [joshfreeman0/joshfreeman0.github.io](https://github.com/joshfreeman0/joshfreeman0.github.io) under `danubia/`. To avoid two copies drifting apart, this repository can copy that folder and reapply the link fixes above.

Do **not** edit the main site from this repository.

### GitHub Actions

Workflow: [`.github/workflows/sync-danubia.yml`](.github/workflows/sync-danubia.yml)

- Run it manually from the Actions tab (`workflow_dispatch`)
- It also runs on a daily schedule (`17 6 * * *` UTC)

The workflow checks out `danubia/` and `search.js` from the main site, runs the sync script, and commits only when the copied files changed.

### Local sync

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/joshfreeman0/joshfreeman0.github.io.git /tmp/joshfreeman0.github.io
git -C /tmp/joshfreeman0.github.io sparse-checkout set --skip-checks danubia search.js
python3 scripts/sync-danubia.py --source /tmp/joshfreeman0.github.io
```

The script copies the Danubia files into the repository root, copies `search.js`, rewrites links and share/canonical URLs, and restores `CNAME` and `.nojekyll`.
