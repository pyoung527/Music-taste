# Graph Report - music-taste-mvp  (2026-04-27)

## Corpus Check
- 14 files · ~10,244 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 23 nodes · 11 edges · 2 communities detected
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]

## God Nodes (most connected - your core abstractions)
1. `Settings` - 4 edges
2. `get_settings()` - 3 edges
3. `create_app()` - 2 edges
4. `Application settings loaded from environment variables.` - 1 edges

## Surprising Connections (you probably didn't know these)
- `create_app()` --calls--> `get_settings()`  [INFERRED]
  apps/api/app/main.py → apps/api/app/core/config.py

## Communities

### Community 0 - "Community 0"
Cohesion: 0.67
Nodes (2): get_settings(), create_app()

### Community 1 - "Community 1"
Cohesion: 0.67
Nodes (3): BaseSettings, Application settings loaded from environment variables., Settings

## Knowledge Gaps
- **1 isolated node(s):** `Application settings loaded from environment variables.`
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 0`** (3 nodes): `main.py`, `get_settings()`, `create_app()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Settings` connect `Community 1` to `Community 0`, `Community 2`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Why does `get_settings()` connect `Community 0` to `Community 1`, `Community 2`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **What connects `Application settings loaded from environment variables.` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._