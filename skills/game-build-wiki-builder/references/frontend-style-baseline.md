# Frontend Style Baseline

## Purpose

Use this file when the skill needs the wiki front-end to stay close to the current local GAC Wiki rather than drifting into a generic or awkward new UI.

This is not an invitation to redesign. It is a preservation rule.

## Default Rule

When the workspace already has a local wiki shell:

- preserve the existing visual language
- preserve the existing page roles
- preserve the existing navigation density
- preserve the existing reading ergonomics

Do not build a second visual system unless the user explicitly asks for a redesign.
Do not treat "clean and simple" as permission to replace the current wiki family with a generic dashboard aesthetic.

## Current Local Visual Direction

The current local wiki uses a restrained encyclopedia-like surface:

- light gray page background
- white content panels
- thin gray borders
- small radius, usually 4px to 6px
- very light shadow only
- blue accent color around `#3366cc`
- serif display headings plus sans-serif body text
- content-first spacing rather than dashboard decoration

The intended feeling is:

- readable
- neutral
- information-dense
- calm
- close to a modern wiki or reference site, not a startup dashboard

## Current Local Typography

Prefer:

- display headings: `Source Han Serif SC`, `Noto Serif SC`, `Songti SC`, `STSong`, `Georgia`, serif
- body text: `Segoe UI`, `PingFang SC`, `Hiragino Sans GB`, `Microsoft YaHei UI`, sans-serif
- mono: `Cascadia Code`, `Consolas`, monospace

Use serif mainly for major headings, not for all body text.

## Current Local Layout Pattern

### Home page

Keep this structure:

1. top hero with brand block and search
2. main column for tracked games, showcase, and latest report
3. side column for watchlist and recent updates

Current feel:

- hero is large but still factual
- side modules are visually secondary
- cards are compact and scannable
- home is a directory surface first, not a marketing landing page

### Game page / reader flow

Keep this structure:

1. game hero with breadcrumb, title, short lead, and small chips
2. two-column reading layout
3. left expandable directory tree
4. right long-form reading pane

Current sizing direction:

- left navigation around 260px
- main reading pane takes the rest
- independent scroll areas for nav and content on large screens
- the reading pane is visually primary, while chips and metadata stay secondary

### Search page

Keep this structure:

1. query header
2. back actions
3. compact result list

Do not turn search into a dashboard or command center.

## Current Local Component Baseline

Preserve these behaviors and visual roles:

- `.hero`: entry surface, not decorative banner
- `.panel`: thin-border content container
- `.game-card-grid`: compact game directory grid
- `.detail-page-layout`: left nav plus right content
- `.wiki-article-nav`: expandable tree navigation
- `.wiki-article-content`: main reading pane
- `.hero-link`: restrained bordered action button
- `.badge`: small supportive metadata chip
- `.section-head`: thin-divider module header, not a card title bar
- `.game-card.active`: subtle active state rather than a dramatic selected tile
- `.wiki-nav-link.active`: light blue selected state inside the directory tree

## Current Local Table Baseline

Tables should stay close to wiki-style reference tables:

- visible header row
- thin borders
- alternating row backgrounds
- compact padding
- support horizontal overflow for wide tables
- images stay small and supportive inside tables
- keep wiki-style zebra rows and header tint
- let wide reference tables breathe instead of forcing them into narrow card layouts

Do not style tables as oversized cards.

## Current Local Image Baseline

Keep:

- inline images with thin border
- readable map and screenshot sizing
- expandable lightbox behavior when useful
- dark contrast background only for assets that need it
- maps, screenshots, and diagrams should read like article figures, not like hero banners

Do not flood overview pages with giant hero art unless that matches an existing pattern.

## What To Avoid

Avoid these drift patterns:

- dark mode by default
- large gradient banners
- oversized rounded cards everywhere
- giant counters or KPI strips
- repeated metadata blocks
- overly decorative chips
- card-within-card dashboards
- hiding the reading pane under too much chrome
- replacing the left directory tree with top-tab navigation only
- turning article headers into oversized marketing hero blocks
- swapping the wiki shell for a dark sticky-nav section site
- using peer pages like heroes, items, systems, stages, and evidence as the primary top-level reading model

If the result looks like a generic SaaS admin page, it has drifted too far.

## Reuse Assets

This skill bundles two reusable front-end baseline assets:

- `assets/wiki-frontstage-baseline.css`
- `assets/wiki-frontstage-skeleton.html`

Use them when:

- the target repo has no front-end yet
- the target repo has drifted too far from the local wiki
- a quick rebuild is needed that should stay visually close to the current local wiki

Treat these assets as the default shell family, not as loose inspiration.

## Acceptance Rule

Before calling the front-end done, ask:

- does it feel like the same wiki family as the current local GAC Wiki
- is the reading pane still the star
- is the left navigation still easy to scan
- are metadata and controls visually secondary
- does the home page still feel like a wiki hub instead of a generic portal
- do the generated pages still look like they belong to the same product family as the current local `site/wiki_app`
- has the front-end avoided drifting into a flat section-site or dark dashboard export

If not, keep refining before closing.
