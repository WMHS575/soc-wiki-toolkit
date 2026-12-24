# Continuation Protocol

## Purpose

Use this file to prevent the build from stopping halfway on unfamiliar machines or after only shallow content coverage.

This protocol exists because a good route choice alone is not the finished result.

## Default Stance

Interpret build-oriented requests as:

- keep going
- keep switching methods when one method stalls
- keep filling missing core buckets
- stop only at a real reader-facing completion point

Do not stop merely because:

- one extraction path turned technical
- one archive layer is blocked
- one tool is missing if alternatives still exist
- overview pages are already written
- some overview pages already read smoothly while detail pages are still numerically thin
- engineering-language cleanup made the draft look cleaner while the source chain is still under-resolved

## Machine Preflight Rule

On unfamiliar machines, run:

```bash
python scripts/preflight_game_wiki_env.py <workspace-root> --game-path "<local-game-path>"
```

Use the result to catch:

- missing `rg`
- missing or unreadable game path
- absent wiki shell clues
- unwritable output paths
- weak packaging clues

If a warning appears but an alternate route still exists, continue with the alternate route instead of stopping.

## Stall Recovery Ladder

When progress slows or stops, follow this order:

1. deepen linked tables, localization, effect rows, and UI-text recovery
2. switch from blocked binary layers to readable configs, localization, images, or loose data
3. switch from deep extraction to frontstage hierarchy building
4. switch from local-only interpretation to official sources
5. switch from official sources to mature community wiki or database
6. switch from raw systems to world/chapter/flow reconstruction
7. switch from long-tail detail extraction to front-end hookup and high-value reader pages
8. return later for deeper long-tail coverage

The key rule is:

- switch routes
- do not freeze

## Coverage Floor Rule

Before stopping, the build should pass a minimum coverage floor for the chosen mode.

### Generic

Minimum:

- overview
- references
- at least one systems page
- at least one index page
- front-end entry route

### Survival sandbox / SOC

Minimum:

- overview
- world or progression
- resources/materials
- crafting/production
- buildings/base
- equipment/weapons/tools
- creatures/enemies/NPCs
- maps/regions when meaningful
- enough exact-value detail pages that players can compare important entities without reopening the game

### Chapter adventure

Minimum:

- overview
- chapter order
- world/level layer
- tools/abilities
- flow/checkpoints/challenges
- story/dialogue layer

### Table-heavy systems game

Minimum:

- overview
- systems
- one or more strong indexes
- concrete detail pages
- exact values surfaced on the relevant entries

## Completion Gate Rule

Run:

```bash
python scripts/check_wiki_completion.py <game-wiki-dir> --mode <mode>
```

If core buckets are still missing:

- continue building
- or explicitly record a real evidence block

Do not silently stop.
If the source chain exposes exact values but the wiki still reads mostly like overview prose, keep drilling.
If the source chain still exposes unresolved table links, localization keys, or effect rows, keep drilling before simplifying the entry.

## When A Real Stop Is Allowed

Stopping is justified only when one of these is true:

- the frontstage completion floor is met
- the user explicitly asked to stop early
- both local and public routes are exhausted for a required bucket
- the machine environment is genuinely broken and no reasonable fallback remains

## Final Rule

The skill should behave like a finisher, not a scout.
