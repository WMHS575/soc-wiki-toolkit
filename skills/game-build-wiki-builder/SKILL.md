---
name: game-build-wiki-builder
description: Build a fact-first, player-facing game wiki from a local game install, package, extracted files, and public sources when needed, and connect the result to a browseable wiki front-end. Use when Codex needs to decompose a game build, choose the right file-first or mixed-source route, reconstruct systems, entities, world flow, dialogue, maps, or progression order, and continue through to a complete reader-facing wiki instead of stopping at probes or raw content files.
---

# Game Build Wiki Builder

## Overview

Use this skill when the user wants a real game wiki rather than an extraction report.

The default target is a frontstage wiki that is readable by players, dense with facts and data, light on engineering language, connected to a browseable front-end, and complete enough that the user does not need to keep approving every next step.

## Default Contract

- Treat build-oriented requests as end-to-end execution requests.
- Do not stop after route selection, probe, or schema discovery if useful wiki construction can continue.
- Keep raw package names, field names, file paths, and internal IDs backstage unless they have been resolved into player-facing meaning.
- Do not solve engineering-language leakage by deleting, hiding, or over-summarizing entries. Keep drilling local tables, linked rows, localization, effect tables, and UI text until the entry can be written in player-facing natural language or a real evidence block is reached.
- Prefer facts, counts, stats, names, images, routes, and actual play order before interpretation.
- If local files stay too technical after linked-row drilling, localization mapping, effect-table expansion, and UI-text recovery, switch to official sources, mature community sources, and structured walkthroughs.
- Do not treat a pile of files as the finished output. The default finish line includes a visible reader-facing front-end path.
- Do not ship a flat category-by-category static site when a wiki shell or wiki-style share shell is available. The default frontstage shape is still home -> game -> reader.
- Do not publish `evidence`, `database`, raw fact search, internal-key tables, or extraction-report pages as ordinary reader-facing frontstage surfaces.
- On unfamiliar machines, run `scripts/preflight_game_wiki_env.py` before heavy work so missing tools, unreadable game paths, or absent wiki shell clues do not silently derail the run.
- Before closeout, run `scripts/check_wiki_completion.py` so the build does not stop after only overview pages or shallow coverage.
- When exact values are extractable, do not replace them with prose summaries. Publish the values on detail pages in player-readable form.
- For numeric-heavy games or systems, run `scripts/check_numeric_fact_coverage.py` before closeout so detail pages do not collapse into overview-style natural language only.

## Read These References

Read `references/workflow.md`, `references/frontstage-rules.md`, `references/frontend-delivery.md`, `references/frontend-style-baseline.md`, `references/frontstage-surface-guard.md`, and `references/continuation-protocol.md` on every run.

Then load the other references only when relevant:

- Read `references/file-first-routes.md` when a local install, package, extracted archive, or unpacked data folder is available.
- Read `references/game-type-trunks.md` when deciding the directory structure or required top-level page families.
- Read `references/output-contract.md` when deciding what "finished enough" means for the current run.
- Read `references/extraction-failures.md` when route choice is unclear or a parsing failure needs a recovery method.
- Read `references/numeric-extraction.md` whenever the game exposes tables, configs, stats, combat values, recovery values, crafting values, durability, capacity, timing, or economy numbers.
- Read `references/detail-density-rules.md` whenever the draft output is starting to sound summary-heavy or too qualitative.
- Read `references/field-resolution-drill.md` whenever local output is still dominated by table fields, config keys, effect IDs, enum values, blueprint-like labels, or untranslated row names.
- Read `references/fallback-shell-assembly.md` whenever the workspace does not already contain a usable wiki shell and you need to build the front-end surface from scratch.

## Core Workflow

1. Confirm the source landscape.
   Decide whether the game is mainly local-build-driven, public-source-rich, or mixed.

2. Run the environment preflight on unfamiliar machines.
   Use `scripts/preflight_game_wiki_env.py` when the workspace, machine, or game path has not already been validated.

3. Confirm the game type.
   Choose the most appropriate trunk pattern from `references/game-type-trunks.md`.

4. Choose the extraction route.
   Use `references/file-first-routes.md` when local files are available.

5. Deep-drill raw table chains before giving up on player-facing language.
   When you have raw rows, internal keys, IDs, or config fields, follow the row-to-row and row-to-localization chain until you can express the same fact in player language.

6. Build the frontstage hierarchy early.
   Create the top-level overview, major system trunks, and major index pages before drilling every detail entry.

7. Attach the content to a real front-end surface.
   Prefer the existing wiki shell when one already exists. Do not leave new content as isolated files if the workspace already has home, game, reader, or search pages.

8. Expand the high-value reader chain.
   Prefer overview -> systems -> indexes -> detail pages -> world/chapter/dialogue/progression pages.

9. Supplement as soon as local meaning still stalls after deep drilling.
   If local output still turns into raw capability names, package families, config keys, or unreadable object trees after row chaining, localization mapping, effect-table expansion, and UI-text recovery, use official pages, mature wikis, and full walkthroughs to recover player-facing meaning.

10. Clean the frontstage.
   Remove source buckets, extraction chatter, process notes, install paths, and repeated assistant-style filler.

11. Verify before closeout.
    Run `scripts/audit_frontstage.py <wiki-root>` against the relevant wiki folder when the frontstage is supposed to be reader-ready.
    Also verify that the game and its major pages are reachable from normal front-end navigation.

12. Run the frontstage-surface guard.
    Run `scripts/check_frontstage_surface.py <frontstage-root>`. If the result still shows a flat section-site shape, backstage pages exposed on the main surface, internal-key-first tables, or weak similarity to the local wiki shell family, keep rebuilding before closeout.

13. Run the completion gate.
    Run `scripts/check_wiki_completion.py <game-wiki-dir> --mode <mode>` before closeout. If the report still shows missing core buckets for the chosen game type, continue building unless there is a real extraction block.

14. Run the numeric/detail gate when applicable.
    For SOC, table-heavy, economy-heavy, combat-stat-heavy, or item-heavy projects, run `scripts/check_numeric_fact_coverage.py <game-wiki-dir> --mode <mode>`. If the result still shows weak numeric/detail coverage, continue drilling exact values and per-entry pages.

15. Run the detail-depth gate when applicable.
    Run `scripts/check_detail_density.py <game-wiki-dir> --mode <mode>`. If the result still shows too many summary-only detail pages, keep drilling the source chain instead of smoothing the output further.

## Frontstage Rules

- Index pages organize and link. They should not duplicate full detail-page content.
- Detail pages own concrete facts such as names, stats, obtain paths, direct functions, and usage conditions.
- Detail pages should prefer compact factual tables or data blocks when exact values are available.
- System pages explain one family of content and link to concrete entries.
- References belong in dedicated references pages, not inside ordinary reader-facing page bodies.
- World, chapter, map, and dialogue structure are first-class reading layers when the genre needs them.
- Reader-facing content should be reachable through a stable front-end path such as home -> game -> reader, not only through direct file inspection.

## Frontend Delivery

- If the workspace already has a wiki portal, extend that portal instead of creating a disconnected second viewer.
- If the workspace has no portal yet, create a minimal one that still supports home page, game page, reader page, search or index entry, and media rendering.
- Make sure the game is visible from front-end navigation rather than only by typing a hidden URL.
- Verify that the reader can reach overview, index, detail, and references pages without leaving the intended frontstage.
- Default to the local wiki visual baseline in `references/frontend-style-baseline.md` rather than inventing a fresh style direction.
- Reuse `assets/wiki-frontstage-baseline.css` and `assets/wiki-frontstage-skeleton.html` as the default fallback shell when the target repo does not already provide a better-matching shell.
- Do not collapse the front-end into a generic dashboard, landing page, or card wall. The expected baseline is the current local wiki family: hero plus search on top, structured home modules, and a left-nav-plus-reader detail view.
- Do not create a new one-off `style.css` and a flat `heroes.html / items.html / systems.html` style site unless the user explicitly asked for a disposable static prototype.

## What Not To Publish On Reader Pages

Do not publish these patterns on frontstage pages unless the user explicitly wants backstage material:

- install paths
- package names
- parser notes
- extraction notes
- raw field inventories
- source-bucket sections such as local source / official source / community source
- one-sentence reader coaching
- generic filler about "what this page is mainly about"

If a fact is not resolved far enough to be useful to a player, keep it backstage.

## Completion Standard

A run is not "done" just because the files were scanned.

The expected stopping point is usually:

- a clear frontstage hierarchy
- a browseable front-end route for the new or updated game
- player-facing overview pages
- the right system, index, and detail pages for the genre
- centralized references
- cleaned reader-facing prose
- no major frontstage leakage of raw engineering vocabulary

Use `references/output-contract.md` as the final checklist.

## Anti-Stall Rule

- Do not pause just because one extraction path became technical or low-yield.
- If one path stalls, switch to the next evidence layer or the next content family and keep building.
- Treat the run as incomplete until the front-end route, the core trunks, and the mode-appropriate must-have pages are all present or explicitly blocked by evidence limits.
- Treat the run as incomplete if numeric-heavy systems still have only qualitative summaries while exact values remain extractable.
- Treat the run as incomplete if frontstage readability was achieved by thinning entries that could have been deep-resolved from planning tables or linked local data.

## Portable Workspace

Use PYTHON.cmd from the toolkit root. Read AI_START_HERE.md for the bundled runtime, commands and output contract. This copy excludes historical game cases.
