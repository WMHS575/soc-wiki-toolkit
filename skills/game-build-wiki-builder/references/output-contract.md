# Output Contract

## Purpose

Use this file to decide whether a wiki build is ready to hand back.

## Minimum Useful Build

A minimum useful build usually includes:

- game overview
- top-level directory structure
- a browseable front-end entry for the game
- major system pages
- at least one index page for each major content family
- references page
- no obvious machine or workspace preflight problems that were left unresolved without fallback

## First Complete Frontstage Build

A strong first complete build usually includes:

- a readable overview page
- a working front-end route such as home -> game -> reader
- correct top-level trunks for the genre
- system pages with real reader value
- index pages that organize the important content families
- detail pages for the high-value entries
- world/chapter/map/progression pages when the genre needs them
- dialogue pages when dialogue and story flow are a meaningful part of the game
- centralized references
- no major frontstage leakage of raw engineering vocabulary
- the mode-appropriate core buckets are present when checked against the completion gate
- numeric-heavy systems and entries expose exact values when those values were extractable

## Genre-Specific Must-Haves

### Survival sandbox / SOC

Must usually include:

- world or progression structure
- survival loop explanation
- resource/material families
- crafting and building families
- equipment or weapon families
- exact detail pages for important entities

### Chapter adventure

Must usually include:

- chapter order
- world or subchapter order
- tools and protagonist abilities
- key flow segments, checkpoints, or progression beats
- story and dialogue structure

### Table-heavy systems game

Must usually include:

- exact searchable indexes
- concrete detail pages
- clear category structure

## Reader-Facing Quality Bar

Before closeout, confirm:

- pages are written for players, not for extraction operators
- duplicated facts are reduced
- images or icons appear where they materially improve recognition
- references are centralized
- unresolved placeholders are gone from frontstage
- the user can navigate to the most important content without already knowing the project structure
- the front-end exposes the game and pages through normal navigation
- the build did not stop after only overview plus a few shallow pages
- numeric-heavy families are not reduced to summary prose only
- backstage and reader surfaces are visibly separated
- player-facing pages are not built around internal-key tables or raw database search

## What Does Not Count As Finished

These states do not count as finished:

- only the route was chosen
- only source pages exist
- content files exist but are not connected to a visible front-end route
- overview exists but major systems are missing
- the run stopped before the mode-appropriate core buckets were filled
- exact values were extractable but never surfaced on the relevant detail pages
- pages are filled with raw IDs, file names, or package names
- pages mostly explain what the agent did instead of what the game contains
- frontstage pages still carry placeholders, source buckets, or extraction chatter
- frontstage readability was achieved by thinning entry facts that could still be resolved from linked local data
- the top navigation exposes evidence, database, raw fact search, or extraction-report pages as ordinary reader destinations
- the output replaced the wiki family shell with a flat section-site

## Final Rule

If a reader opens the wiki and still needs an explanation of how to read the extraction output, the frontstage is not done yet.
