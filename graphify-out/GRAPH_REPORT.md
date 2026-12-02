# Graph Report - video-style-creator  (2026-12-03)

## Corpus Check
- Corpus is ~323 words - fits in a single context window. You may not need a graph.

## Summary
- 19 nodes · 18 edges · 5 communities (3 shown, 2 thin omitted)
- Extraction: 67% EXTRACTED · 33% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.87)
- Token cost: 63,217 input · 0 output

## Community Hubs (Navigation)
- Skill tuzilişi
- Loyiha va foydalanuvçi
- Graphify sozlamasi
- Xotira sikli

## God Nodes (most connected - your core abstractions)
1. `Skill folder structure (.claude/skills/<name>/SKILL.md)` - 5 edges
2. `Xotira (MEMORY.md)` - 5 edges
3. `graphify skill (/graphify)` - 4 edges
4. `Shared memory across two computers` - 3 edges
5. `video-style-creator project` - 3 edges
6. `video-style skill (example)` - 2 edges
7. `Claude uçun qoidalar (CLAUDE.md rules)` - 2 edges
8. `video-style-creator (README)` - 2 edges
9. `SKILL.md frontmatter (name, description)` - 1 edges
10. `Read MEMORY.md at session start` - 1 edges

## Surprising Connections (you probably didn't know these)
- `graphify skill (/graphify)` --implements--> `Skill folder structure (.claude/skills/<name>/SKILL.md)`  [INFERRED]
  CLAUDE.md → .claude/skills/README.md
- `Claude uçun qoidalar (CLAUDE.md rules)` --references--> `Skill folder structure (.claude/skills/<name>/SKILL.md)`  [EXTRACTED]
  CLAUDE.md → .claude/skills/README.md
- `video-style-creator project` --references--> `Skill folder structure (.claude/skills/<name>/SKILL.md)`  [EXTRACTED]
  MEMORY.md → .claude/skills/README.md
- `TODO: write first video style skill` --conceptually_related_to--> `video-style skill (example)`  [INFERRED]
  MEMORY.md → .claude/skills/README.md
- `Claude uçun qoidalar (CLAUDE.md rules)` --references--> `Xotira (MEMORY.md)`  [EXTRACTED]
  CLAUDE.md → MEMORY.md

## Hyperedges (group relationships)
- **Cross-computer memory sync workflow** — claude_shared_memory_system, claude_session_start_read_memory, claude_update_commit_push_memory, memory_memory_file [EXTRACTED 1.00]

## Communities (5 total, 2 thin omitted)

### Community 0 - "Skill tuzilişi"
Cohesion: 0.40
Nodes (5): Claude uçun qoidalar (CLAUDE.md rules), Skill folder structure (.claude/skills/<name>/SKILL.md), SKILL.md frontmatter (name, description), video-style skill (example), TODO: write first video style skill

### Community 1 - "Loyiha va foydalanuvçi"
Cohesion: 0.40
Nodes (4): Done 2026-12-02: repo and memory system set up, User: video editor (Reels and ad videos), video-style-creator project, video-style-creator (README)

### Community 2 - "Graphify sozlamasi"
Cohesion: 0.50
Nodes (3): graphify skill (/graphify), pip package graphifyy, Done 2026-12-03: graphify installed

## Knowledge Gaps
- **7 isolated node(s):** `SKILL.md frontmatter (name, description)`, `pip package graphifyy`, `User: video editor (Reels and ad videos)`, `TODO: write first video style skill`, `Decision 2026-12-02: archive 45 old GitHub repos, disconnect apps` (+2 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 11 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Skill folder structure (.claude/skills/<name>/SKILL.md)` connect `Skill tuzilişi` to `Loyiha va foydalanuvçi`, `Graphify sozlamasi`?**
  _High betweenness centrality (0.592) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `graphify skill (/graphify)` (e.g. with `Skill folder structure (.claude/skills/<name>/SKILL.md)` and `Done 2026-12-03: graphify installed`) actually correct?**
  _`graphify skill (/graphify)` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `SKILL.md frontmatter (name, description)`, `pip package graphifyy`, `User: video editor (Reels and ad videos)` to the rest of the system?**
  _7 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Why does `Xotira (MEMORY.md)` connect `Xotira sikli` to `Skill tuzilişi`, `Loyiha va foydalanuvçi`?**
  _High betweenness centrality (0.363) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `video-style-creator project` (e.g. with `User: video editor (Reels and ad videos)` and `video-style-creator (README)`) actually correct?**
  _`video-style-creator project` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Why does `graphify skill (/graphify)` connect `Graphify sozlamasi` to `Skill tuzilişi`?**
  _High betweenness centrality (0.294) - this node is a cross-community bridge._