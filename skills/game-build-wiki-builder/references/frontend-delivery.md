# Frontend Delivery

## Purpose

Use this file to prevent the skill from stopping at content files alone.

The expected result is not just "a set of markdown pages exists". The expected result is "the wiki can be opened and read through a front-end that matches the existing product surface".

## Default Rule

If the workspace already has a wiki shell, portal, app, or reader surface:

- extend it
- preserve its route structure
- preserve its navigation model
- preserve its frontstage/backstage separation
- preserve its visual baseline unless the user explicitly asks for a redesign

Do not generate a disconnected pile of pages and call the job finished.

## Required Front-End Surfaces

Unless the user explicitly asks for backstage-only work, the skill should leave behind a visible reader path that includes most or all of these layers:

- home page
- game page
- reader page
- search entry or index entry
- references page

For many repos this means a path like:

- home -> game -> page

## Existing Shell First

If the repo already contains a wiki app, portal, or reader shell:

- add the new game to the game list, manifest, or navigation source
- hook the new page hierarchy into the left navigation or equivalent directory UI
- make overview pages the main landing point, not hidden detail pages
- ensure images and local media render in the same way as existing games
- keep the same typography, panel treatment, nav density, and page-role layout as the existing local wiki
- keep the same home-module order, directory-tree behavior, reader-pane emphasis, and table/image treatment as the existing local wiki

Prefer extending the current shell over inventing a second viewer.
Do not replace a wiki shell with a flat export made of peer pages such as `heroes.html`, `items.html`, `systems.html`, `stages.html`, and similar section pages at the top level.

## If No Shell Exists

Build a minimal but usable front-end that still supports:

- landing on a home page
- opening one game page
- navigating to overview, systems, indexes, and details
- rendering images and media
- reaching references without mixing them into every content page

The goal is still a browseable wiki, not a file dump.

When doing this from scratch, use the bundled baseline assets and the visual rules in `frontend-style-baseline.md` so the result stays close to the local GAC Wiki family.
Use the bundled shell as a structural baseline, not only as a color reference. Preserve its page regions, class roles, and reader-first emphasis.
If no shell exists, instantiate the bundled wiki family shape instead of improvising a one-off static microsite.
Read `fallback-shell-assembly.md` before building from scratch so the fallback shell keeps the expected home/search/detail-reader structure.

## Navigation Rules

- Large page families should appear as grouped or expandable navigation, not one flat unstructured list.
- The reader should be able to understand page depth from the UI.
- Search should favor frontstage pages, not raw source records or backstage notes.
- Game pages should act as structured entry points, not just as long page lists.
- Reader pages should keep a visible left directory tree and a dedicated right reading pane on desktop unless the user explicitly wants a different layout.
- Do not place backstage pages such as evidence, extraction report, database search, or raw crosswalk pages in the same top-level navigation tier as player-facing reading pages.

## Local Verification

Before calling the build finished, verify:

- the front-end starts or is already running
- the intended game appears in navigation
- the overview page opens from normal navigation
- at least one index page and one detail page open from normal navigation
- local images or media render
- the page is readable without backend or extraction noise

## What Does Not Count As Front-End Completion

These do not count as a finished front-end result:

- files exist on disk but are not wired into navigation
- the only way to open a page is by typing a hidden direct URL
- the game exists in content files but not on the home page or game list
- the reader page opens but the left navigation is missing or broken
- images do not load
- the page tree is only visible backstage
- the front-end is technically usable but visually reads like a generic SaaS dashboard rather than the current local wiki family
- the front-end is a flat section-site with no clear home -> game -> reader hierarchy

## Product-Surface Priority

When choosing between spending the next hour on:

- one more long-tail detail page
- or making the current game actually visible and browsable in the front-end

prefer the front-end integration first.
