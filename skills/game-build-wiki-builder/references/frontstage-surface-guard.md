# Frontstage Surface Guard

## Purpose

Use this file when deciding whether the generated front-end is still a wiki frontstage or has drifted into a raw export, backstage report, or one-off static microsite.

## Core Rule

The frontstage should behave like a reader-facing wiki surface.

It should not drift into:

- a flat section-site
- a dark dashboard export
- a raw database browser
- an evidence report
- an internal-key crosswalk

## Expected Surface Shape

Default target:

- home page
- game page
- reader page
- left directory tree on desktop
- right reading pane on desktop
- search as support, not as the primary reading model

If no existing shell is available, instantiate the bundled wiki-family shell instead of improvising a new page family.

## Failure Signatures

Treat these as failure signatures:

- top-level peer pages such as `heroes.html`, `items.html`, `systems.html`, `stages.html`, and similar section pages with no clear home -> game -> reader hierarchy
- top-level pages named `evidence`, `database`, `facts`, `strings`, `tables`, `sources`, or `extraction`
- tables led by columns like internal key, row key, ID, or raw table name
- pages that explain IL2CPP, Addressables, metadata versions, bundle counts, typetree statistics, or extraction coverage as ordinary reader content
- a visual shell that looks unrelated to the local GAC Wiki family when a matching shell was available or bundled

## Reader-Facing Table Rule

Reader-facing tables should usually lead with:

- name
- category
- effect
- obtain path
- usage
- chapter or world placement

They should not usually lead with:

- internal key
- row ID
- table name
- extraction source

## Backstage Boundary

Some raw material may still be useful backstage:

- evidence chains
- extraction logs
- internal-key crosswalks
- raw dataset search
- parser outputs

Keep those out of the normal reader path unless the user explicitly asks for a backstage pack.

## Validation Rule

Before closing, run:

```bash
python scripts/check_frontstage_surface.py <frontstage-root>
```

If the guard reports flat-section drift, backstage exposure, internal-key-first pages, or weak shell similarity, keep rebuilding the surface before closeout.
