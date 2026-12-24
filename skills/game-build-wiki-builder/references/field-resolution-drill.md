# Field Resolution Drill

## Purpose

Use this file when the local source chain still speaks in planning-table language instead of player language.

This is the core rule:

- do not hide the entry just because the current layer is technical
- keep drilling the table chain until the same fact can be written naturally

## What Counts As A Raw Signal

These are not finished reader facts:

- field names
- config keys
- effect IDs
- buff IDs
- status IDs
- enum names
- table names
- row IDs
- blueprint-like names
- asset-path labels

They are investigation clues.

## Drill Order

When a page is still dominated by raw clues, follow this order:

1. identify the owning row
2. follow linked row IDs into related tables
3. resolve localization keys into display names
4. resolve effect rows into concrete player effects
5. resolve units, direction, target, and trigger conditions
6. resolve asset rows into icons, portraits, screenshots, or visible objects
7. resolve category rows into player-facing families
8. only after that, write the frontstage text

## Typical Row Chains

Common drill paths:

- item row -> localization row -> effect row -> buff row -> UI tooltip
- weapon row -> ammo row -> damage row -> reload row -> upgrade row
- building row -> recipe row -> unlock row -> station row -> function text
- food row -> status row -> recovery row -> spoil row -> consumption text
- ability row -> effect row -> cooldown row -> target row -> tutorial or tooltip text

## Translation Rule

The goal is not to expose the table faithfully.

The goal is to preserve the information while changing the language layer.

Good:

- `food +45, water +20, spoil time 10 min`
- `unlocks at workbench tier 2`
- `adds bleeding for 6 s on hit`

Bad:

- `effect_id=3021`
- `param1=45`
- `Buff_Bleed_Short`

## When To Switch To Public Supplementation

Only switch after you have already tried:

- linked-row expansion
- localization mapping
- effect-table expansion
- UI text recovery
- visible asset matching

If those still do not recover player language, then supplement with stronger public sources.

## Failure Mode To Avoid

Wrong response:

- delete the raw field
- smooth it into generic prose
- leave the page as a light summary

Correct response:

- keep chasing linked rows until the fact becomes readable
- or explicitly record that the chain is blocked

## Final Rule

Reader-facing natural language should be the result of deeper resolution, not the excuse for shallower extraction.
