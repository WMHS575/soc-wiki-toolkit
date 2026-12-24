# Fallback Shell Assembly

## Purpose

Use this file when the workspace does not already have a usable wiki shell and you still need to deliver a reader-facing wiki front-end.

## Default Rule

If no shell exists, build one wiki-family shell.

Do not build a loose pack of peer pages such as:

- `heroes.html`
- `items.html`
- `systems.html`
- `stages.html`
- `enemies.html`
- `database.html`
- `evidence.html`

as the primary site model.

## Expected Fallback Shape

Prefer a shell that still feels like the local GAC Wiki family:

1. one entry page
2. one home surface
3. one search surface
4. one game/detail reader surface
5. one left directory tree
6. one right reading pane

If the front-end is static, keep those roles inside the shell instead of flattening them into many unrelated pages.

## Required Shell Pieces

From the bundled assets, keep these structural ideas intact:

- `.shell`
- `.hero`
- `.hero-panel`
- `.layout`
- `.detail-page-layout`
- `.wiki-article-nav`
- `.wiki-article-content`
- `.search-page-header`

These are not decorative class names. They represent the expected reader surface.

## Navigation Rule

Default user path should still read like:

- home
- game
- reader page

Search should support that path, not replace it.

## Content Mapping Rule

Map extracted content into:

- overview pages
- system pages
- index pages
- detail pages
- references page

Do not map raw datasets into top-level public pages.

## Backstage Rule

If you need:

- evidence
- extraction notes
- raw fact search
- internal-key crosswalks

keep them outside the normal reader surface, or omit them from the delivered frontstage package.

## Final Rule

When building from scratch, the fallback shell should look like a simplified clone of the current local wiki family, not like a separate product.
