# Game Type Trunks

## Purpose

Use this file to choose the top-level reader-facing structure before creating lots of pages.

The right trunk pattern reduces duplication and makes the wiki easier to scale.

## 1. Survival Sandbox / SOC

Use this pattern for games centered on gathering, crafting, base building, survival pressure, vehicles, open exploration, or long-term world progression.

Examples:

- Rust
- Raft
- ARK: Survival Evolved
- Don't Starve
- Dune: Awakening

Required top-level trunks:

- overview
- world and progression
- survival and core loop
- resources and materials
- crafting and production
- buildings and base structures
- tools, weapons, and equipment
- creatures, enemies, or NPCs
- maps and regions
- vehicles or traversal when relevant
- references

Must-have detail families:

- item entries
- weapon entries
- building entries
- creature or enemy entries
- region or island entries when meaningful

Must-have data types:

- obtain path
- crafting path or unlock path
- consumption or recovery values when relevant
- weapon damage, ammo, fire rate, and reload when relevant
- building costs and function
- stack size, weight, durability, and storage impact when relevant
- per-entry exact values should be visible on the relevant detail pages, not only mentioned in system summaries

## 2. Chapter-Based Co-op / Adventure / 3D Platformer

Use this pattern for games whose value is heavily tied to progression order, worlds, chapters, checkpoints, tools, encounters, and story flow.

Examples:

- It Takes Two
- Split Fiction

Required top-level trunks:

- overview
- gameplay and systems
- world and level design
- chapter directory
- tools, abilities, or key mechanics
- story and dialogue
- characters
- references

Must-have page families:

- chapter overview pages in actual play order
- world pages under each chapter when relevant
- checkpoint or flow-segment pages when map extraction is weak
- protagonist ability tables by world or chapter
- tool pages with interaction and puzzle usage
- dialogue pages ordered by play sequence, including transitions and cutscenes

Map rule:

- if the spatial layer is trustworthy, use maps
- if it is not trustworthy, use flow pages and checkpoint structure instead

## 3. Table-Heavy System Game

Use this pattern when the game exposes clear data tables, config sheets, or menu-facing catalogs and the reader mainly needs searchable entities plus exact values.

Examples:

- bidding, management, card, tactics, hero, or strategy titles with strong data tables

Required top-level trunks:

- overview
- systems
- master catalogs
- entity detail pages
- progression or modes when relevant
- references

Must-have characteristics:

- exact searchable tables
- strong detail pages
- minimal narrative filler
- no substitution of exact values with summary-only prose

## 4. Character / Action / Animation-Heavy Game

Use this as an overlay pattern, not always as the whole wiki.

Apply it when player actions, combat animations, abilities, or readable move sets are a major reader need.

Examples:

- It Takes Two action catalogs
- games with readable animation assets or clear move families

Add these page families when justified:

- action catalog
- character action groups
- tool or ability action groups
- timing / duration / frame data pages when extractable
- preview images or GIFs when a real preview pipeline exists

Important rule:

- do not flood the frontstage with every fragment clip
- group fragments under player-facing actions

## 5. Map-Heavy Open World

Use this pattern when readers need spatial orientation as much as system explanation.

Required top-level trunks:

- overview
- world map or region atlas
- points of interest
- progression regions
- resources by region
- encounters or dungeons by region
- references

Important rule:

- only use a map layer if it is trustworthy and readable
- if the map is weak, downgrade it and rely on region pages or flow pages

## Genre Overlay Rules

Multiple patterns can coexist.

Typical combinations:

- SOC + map-heavy open world
- chapter adventure + character/action-heavy
- table-heavy + system-heavy economy

Pick one primary trunk pattern, then add overlays only where they clearly help the reader.
