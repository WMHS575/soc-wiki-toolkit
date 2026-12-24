# File-First Routes

## Purpose

Use this file when the local game install, extracted package, or readable data folder is a major source of truth.

## Route Selection

Choose the route that exposes player-facing meaning fastest.

### Table-First

Use when:

- readable configs, csv, json, xml, ini, or datatables already expose near-player-facing names
- localization is easy to pair with raw rows
- the game is menu-heavy or entity-heavy

Best early outputs:

- item catalogs
- skill catalogs
- quest or achievement catalogs
- numeric detail pages

### Package-First

Use when:

- the game is Unreal or UE5
- package families are readable
- icons, map textures, UI panels, thumbnails, or localized card text can be extracted before perfect numeric decoding

Best early outputs:

- overview pages
- icon-backed catalogs
- map or region pages
- early detail pages

### Assembly / Script-First

Use when:

- the game exposes logic in readable assemblies, prefabs, scripts, or scriptable objects
- code-side labels can be paired with localization and assets

Best early outputs:

- system pages
- entity family pages
- rule pages

## Default Order Inside File-First Work

1. identify engine and packaging style
2. identify localization sources
3. identify visible assets
4. identify readable data tables or configs
5. identify the first frontstage-friendly page families
6. build overview and indexes before full detail coverage
7. deepen numeric or per-entry coverage

Important balance:

- build the overview layer early
- but do not declare the family complete until the exact values and per-entry pages have been deepened where the source chain allows it

## Numeric Surface Probe

Before calling a detail family verified, check whether locally readable exact values exist.

Look for:

- damage
- durability
- capacity
- stack size
- weight
- cost
- recovery amount
- fire rate
- reload time
- effect duration
- unlock requirement
- crafting input and output

Separate these cases:

- confirmed exact value
- confirmed that the layer exists but the value is still unresolved
- blocked by encryption or unreadable archive

Do not pretend blocked values were verified.
Do not let a prose summary stand in for a value that was extractable.

## The Public-Supplement Switch

Switch immediately when local output becomes too technical for frontstage writing.

Typical triggers:

- mostly capability or manager names
- raw blueprint or prefab names with no visible meaning
- object trees that do not explain the player route
- maps that are too abstract to read
- dialogue order that is easier to recover externally

Preferred supplements:

- official site and official media
- mature wiki or database
- structured text walkthrough
- full chapter or mission guide
- stable video walkthrough only when text structure is missing

## Unreal-Specific Rules

For Unreal or UE5 projects:

- prioritize package families that expose UI, localization, icons, maps, or card text
- do not wait for perfect binary decoding to start the frontstage
- if maps are weak but chapters and checkpoints are readable, use flow pages instead of forcing fake maps
- if actions are valuable and animation assets are readable, build grouped action pages and only preview representative high-value actions

## Image Rules

Prefer this order:

1. local extracted image
2. local reconstructed or captured image
3. official image
4. mature public wiki image when allowed and useful

Avoid hotlinking unstable external images into the final wiki when local storage is feasible.
