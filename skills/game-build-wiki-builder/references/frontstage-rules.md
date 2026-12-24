# Frontstage Rules

## Core Rule

Frontstage wiki pages are for readers to learn the game, not for the agent to narrate its extraction work.

Default priority:

1. facts first
2. data first
3. player-perceivable content first
4. real game structure first
5. interpretation second
6. process backstage only

## The Player-Facing Resolution Gate

Treat these as clues, not frontstage conclusions:

- field names
- table names
- file names
- asset names
- package names
- config keys
- internal IDs
- enums
- object paths

Before frontstage publication, try to resolve each clue into at least one of these:

- in-game display name
- tooltip or UI label
- image, icon, screenshot, or visible object
- player concept such as item, enemy, status, route, map, challenge, action, tool, dialogue, or reward
- concrete number with target, direction, unit, and condition

If you cannot resolve the clue that far, keep it backstage.
Before accepting that outcome, first deepen the row chain, linked tables, localization, effect tables, and UI text as far as the local build allows.

## Facts-First Page Shapes

### Overview page

Should usually contain:

- basic game information
- core loop
- main progression structure
- major systems
- links to the main trunks

### System page

Should usually contain:

- what the system is
- major categories
- confirmed rules or parameters
- where players encounter it
- links to detail pages

### Index page

Should usually contain:

- one organizing logic
- short factual columns
- links to detail pages

Index pages organize. They should not carry every paragraph from the detail pages.
Index pages should also avoid leading with internal keys, table IDs, or extraction-oriented code columns.

### Detail page

Should usually contain:

- name
- category
- confirmed numbers or fields
- obtain path, unlock path, or location
- direct gameplay function
- nearby related entries

For numeric-heavy entries, prefer a compact factual table or value block over prose-only presentation.

### World / chapter / level page

Should usually contain:

- actual play order
- route segments or checkpoints when relevant
- tools, abilities, or mechanics used there
- key encounters, interactables, fights, puzzles, or challenges
- story and dialogue links when relevant

### Dialogue page

Should usually contain:

- actual sequence
- speaker
- Chinese and English when available
- placement in chapter, world, or transition

## What Must Stay Out Of Frontstage

Do not leave these on ordinary reader pages:

- source buckets such as local source / official source / community source
- extraction notes
- parser notes
- install paths
- file inventories
- package family chatter
- evidence pages
- database pages
- raw fact search pages
- internal-key crosswalk pages
- string-table dumps
- assistant-style coaching such as "what to focus on while reading this page"
- generic "why this matters" filler that repeats the obvious

Also do not solve these problems by thinning or deleting entry facts that could still be resolved locally.
If a crosswalk between player wording and internal keys is still useful, keep it backstage or in a dedicated non-reader appendix outside the normal frontstage path.

## One Fact, One Home

Use this ownership rule:

- detail page owns the concrete fact
- index page owns the organization
- system page owns the family explanation
- overview page owns the entry points
- references page owns the source list

Avoid duplicating the same long explanation across all five.

## Images

Use images when they materially improve reading:

- item icons
- character portraits
- map captures
- system screenshots
- official key art on overview pages

Avoid image spam that does not help the reader identify the content.

## Wording Rules

- Prefer direct statements over coaching.
- Prefer specific facts over abstract prose.
- If a number is unconfirmed, omit it or mark it as unconfirmed briefly.
- Do not fill missing facts with generic interpretation.
- If translation is needed, prefer Chinese plus the original English name when useful.
- If an exact value is known, show the exact value first and explain it second.
- If an entry is still too technical, deepen the source resolution before simplifying the prose.
- Do not turn a page into a reader-facing entry merely by placing player text next to raw keys.
