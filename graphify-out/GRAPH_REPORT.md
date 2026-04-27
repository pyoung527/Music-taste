# Graph Report - music-taste-mvp  (2026-04-27)

## Corpus Check
- 16 files · ~10,731 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 34 nodes · 29 edges · 2 communities detected
- Extraction: 79% EXTRACTED · 21% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.55)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]

## God Nodes (most connected - your core abstractions)
1. `Base` - 7 edges
2. `Settings` - 4 edges
3. `AudioClip` - 3 edges
4. `TasteSession` - 3 edges
5. `ClipRating` - 3 edges
6. `TasteProfile` - 3 edges
7. `SessionFeedback` - 3 edges
8. `get_settings()` - 3 edges
9. `create_app()` - 2 edges
10. `Application settings loaded from environment variables.` - 1 edges

## Surprising Connections (you probably didn't know these)
- `create_app()` --calls--> `get_settings()`  [INFERRED]
  apps/api/app/main.py → apps/api/app/core/config.py
- `AudioClip` --uses--> `Base`  [INFERRED]
  apps/api/app/db_models.py → apps/api/app/core/db.py
- `TasteSession` --uses--> `Base`  [INFERRED]
  apps/api/app/db_models.py → apps/api/app/core/db.py
- `ClipRating` --uses--> `Base`  [INFERRED]
  apps/api/app/db_models.py → apps/api/app/core/db.py
- `TasteProfile` --uses--> `Base`  [INFERRED]
  apps/api/app/db_models.py → apps/api/app/core/db.py

## Communities

### Community 0 - "Community 0"
Cohesion: 0.44
Nodes (8): Base, Base, AudioClip, ClipRating, SessionFeedback, TasteProfile, TasteSession, DeclarativeBase

### Community 1 - "Community 1"
Cohesion: 0.29
Nodes (5): BaseSettings, get_settings(), Application settings loaded from environment variables., Settings, create_app()

## Knowledge Gaps
- **1 isolated node(s):** `Application settings loaded from environment variables.`
  These have ≤1 connection - possible missing edges or undocumented components.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Base` connect `Community 0` to `Community 2`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Base` (e.g. with `AudioClip` and `TasteSession`) actually correct?**
  _`Base` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Application settings loaded from environment variables.` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._