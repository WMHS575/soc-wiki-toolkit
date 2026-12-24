# Numeric Extraction

## Purpose

Use this file when the game exposes exact numbers and the wiki should preserve them instead of flattening them into summary prose.

Typical targets:

- damage
- DPS
- ammo
- reload time
- fire rate
- durability
- stack size
- weight
- capacity
- cost
- price
- crafting input and output
- recovery amount
- food, water, health, stamina, sanity, or status values
- build time
- effect duration
- unlock thresholds

## Default Rule

If a number is extractable from the local build or a strong official source, publish it in player-readable form.

Do not replace:

- `32 damage`
- `stack size 100`
- `reload 2.8 s`
- `durability 400`

with vague prose like:

- "high damage"
- "large stack"
- "reloads fairly quickly"
- "lasts a long time"

## Extraction Order

1. scan loose configs, csv, json, xml, ini, readable datatables, and gameplay settings
2. map raw rows to localization or UI labels
3. follow linked effect, buff, cost, ammo, recipe, or upgrade rows when one row is not enough
4. resolve units, direction, conditions, and duration
5. separate defaults from ranges or upgrades
6. publish exact values on detail pages

## Publishing Rule

When a number is confirmed, write it in reader terms:

- target
- direction
- unit
- trigger or condition

Examples:

- `food +45`
- `water +30`
- `reload time 2.8 s`
- `craft cost: 20 wood, 8 stone`
- `durability 400`
- `stack size 100`

Do not expose raw parameter names such as `param1`, `effect_id`, or `buff_id` on the frontstage.

## Detail Page Rule

For numeric-heavy entries, detail pages should usually contain:

- name
- category
- image when useful
- exact values
- obtain or unlock path
- direct function
- neighboring entries

If the game is item-heavy or weapon-heavy, exact values are not optional garnish. They are part of the core reader value.

## Blocked Layers

If the archive is blocked and exact values cannot be confirmed:

- say the exact value is not yet confirmed
- do not hallucinate a plausible number
- do not silently replace the missing number with a vague adjective
- do not stop the drill before linked rows and localization have been exhausted

## Final Rule

Natural language should explain the number, not replace the number.
