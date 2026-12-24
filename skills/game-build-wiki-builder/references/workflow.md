# Workflow

## Purpose

Use this workflow to turn a raw game request into a finished reader-facing wiki build.

Default interpretation of a request such as "turn this game into a wiki" or "build a wiki for this local game folder":

1. choose the route
2. gather evidence
3. build the hierarchy
4. keep going until there is a first complete frontstage version

Do not stop after a probe unless:

- the user explicitly asked for analysis only
- the route is blocked
- a choice has destructive consequences
- a choice has major hidden cost or time tradeoffs

## Step 1: Establish the Evidence Ladder

Use this priority order:

1. local build and extracted file evidence
2. official website, store page, patch notes, official announcements
3. mature community wiki or database
4. structured full walkthroughs, mission lists, chapter guides, or video-backed summaries
5. low-trust discussion sources only when necessary

If multiple layers disagree:

- prefer the stronger source
- keep the weaker source out of frontstage until verified

## Step 2: Run A Machine Preflight On Unfamiliar Setups

When the machine, workspace, or game path has not already been validated, run:

```bash
python scripts/preflight_game_wiki_env.py <workspace-root> --game-path "<local-game-path>"
```

Use the result to catch missing tools, unreadable paths, weak packaging clues, or a missing wiki shell before the main build drifts or stalls.

## Step 3: Confirm the Game Type

Pick the most suitable trunk pattern from `game-type-trunks.md`.

Always decide this before building lots of pages, because the wrong trunk structure creates duplication and cleanup work later.

## Step 4: Confirm the Main Route

Choose the dominant route:

- local build available and important -> file-first or mixed
- public sources already mature -> public-heavy or mixed
- Unreal or UE5 with readable packages -> package-first
- readable configs/tables/localization -> table-first
- chapter adventure with weak map extraction -> flow-first plus walkthrough supplementation

Read `file-first-routes.md` if local files are involved.

## Step 5: Deep-Drill Raw Field Chains Before You Thin The Writing

If the local layer still reads like planning tables, do not smooth it prematurely.

Before summarizing, follow the local fact chain:

- owning row
- linked rows
- localization
- effect or buff rows
- unit and condition resolution
- UI text or tooltip recovery
- visible asset matching when useful

Read `field-resolution-drill.md` whenever the page is still dominated by config keys, row IDs, untranslated labels, or effect names.

Only switch away from the local route after this chain has been tried far enough to show a real block.

## Step 6: Build the Frontstage Hierarchy Early

Do not wait for perfect detail extraction before building the reader chain.

Build these first:

- game overview
- top-level trunks
- one page per major system family
- one index page per large content family
- world/chapter/progression layer when the genre needs it
- references page

## Step 7: Wire The Content Into The Front-End

Read `frontend-delivery.md` for the exact product-surface rule.

Default behavior:

- if the workspace already has a wiki shell, hook the new game and pages into that shell
- if not, create a minimal browseable shell instead of leaving the result as raw files

At this step, make sure the reader can actually open the new content through the intended navigation.
If you are building without an existing shell, instantiate the bundled wiki-family shell instead of inventing a flat page-per-section site.
Read `fallback-shell-assembly.md` whenever you have to build this fallback shell from scratch.

## Step 8: Build the Reader Chain in the Right Order

Default order:

1. overview
2. major system pages
3. major index pages
4. world/chapter/map/progression pages when relevant
5. detail pages
6. dialogue or cutscene pages when relevant
7. deep catalogs and long-tail entries

This keeps the wiki usable early, even while long-tail content is still growing.

## Step 9: Switch to Public Supplementation Early Enough

Do not let the frontstage stall on raw technical names.

Switch to public supplementation when:

- local names are mostly managers, capability objects, blueprint names, or asset IDs
- map extraction is low-trust
- world structure exists locally but the player flow is unreadable
- cutscenes or dialogue order are easier to recover from walkthroughs or transcripts
- images are needed and the package does not expose good ones
- row chaining, localization, effect-table expansion, and UI-text recovery have already been pushed far enough to show a real local ceiling

When switching:

- keep the final frontstage grounded in facts
- do not copy long source text
- summarize in your own words
- align public flow back to local structure when possible

## Step 10: Apply the Frontstage Cleanup Pass

Before calling a page reader-ready:

- remove source-bucket sections from ordinary pages
- remove process and engineering language
- merge duplicate facts so each fact has one clear home
- simplify headings that read like reports instead of encyclopedia entries
- convert raw identifiers into names, images, or explained values
- remove reader-facing database, evidence, and raw-crosswalk pages from the main navigation surface

Do not use cleanup as an excuse to thin facts that are still locally recoverable.

## Step 11: Verify Rendering and Navigation

Check:

- pages are reachable from the intended directories
- pages are reachable from the intended front-end navigation
- index pages point to the right detail pages
- overview pages do not bury critical navigation
- images load
- no obvious placeholder or unresolved source tag remains
- the game can be reached without typing hidden URLs

## Step 12: Audit Player-Facing Quality

Run:

```bash
python scripts/audit_frontstage.py <wiki-root>
```

Use the report to catch:

- raw IDs
- asset or file names
- install paths
- source-bucket headings
- placeholder markers
- coaching-style headings that belong in backstage notes

## Step 13: Run The Completion Gate

Run:

```bash
python scripts/check_wiki_completion.py <game-wiki-dir> --mode <mode>
```

If the report still shows missing core buckets for the selected game type, continue building unless there is a real evidence block.

## Step 14: Run The Numeric Gate When Applicable

For SOC, survival, item-heavy, weapon-heavy, economy-heavy, or table-heavy projects, run:

```bash
python scripts/check_numeric_fact_coverage.py <game-wiki-dir> --mode <mode>
```

If the report still shows weak numeric or detail density:

- continue extracting exact values
- continue building per-entry pages
- continue upgrading prose-only pages into data-carrying pages

## Step 15: Run The Detail-Density Gate When Applicable

Run:

```bash
python scripts/check_detail_density.py <game-wiki-dir> --mode <mode>
```

If the report still shows too many sparse detail pages:

- deepen the source chain further
- expand summary-only pages into real entry pages
- add exact values, tables, compatibility blocks, obtain paths, or usage conditions where extractable

## Step 16: Close Out With the Real Next Action

End the run with one concrete next action, such as:

- expand long-tail entries
- deepen stats extraction
- add images
- clean dialogue order
- refine world and level design pages
- package the wiki for sharing

Do not end with a vague statement that the route was merely identified.
