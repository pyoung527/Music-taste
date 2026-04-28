# Graph Report - music-taste-mvp  (2026-04-28)

## Corpus Check
- 39 files · ~15,286 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 131 nodes · 184 edges · 10 communities detected
- Extraction: 68% EXTRACTED · 32% INFERRED · 0% AMBIGUOUS · INFERRED: 58 edges (avg confidence: 0.76)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]

## God Nodes (most connected - your core abstractions)
1. `analyze_taste()` - 10 edges
2. `complete_session()` - 10 edges
3. `ClipSignal` - 7 edges
4. `RatedClip` - 7 edges
5. `select_clip_queue()` - 7 edges
6. `create_session()` - 7 edges
7. `Base` - 7 edges
8. `rate_clip()` - 6 edges
9. `RatingValue` - 6 edges
10. `SelectableClip` - 5 edges

## Surprising Connections (you probably didn't know these)
- `get_session()` --calls--> `_load_session()`  [INFERRED]
  apps/api/app/core/db.py → apps/api/app/routers/sessions.py
- `TasteSession` --calls--> `create_session()`  [INFERRED]
  apps/api/app/db_models.py → apps/api/app/routers/sessions.py
- `ClipSignal` --calls--> `complete_session()`  [INFERRED]
  apps/api/app/services/taste_analysis.py → apps/api/app/routers/sessions.py
- `RatedClip` --calls--> `complete_session()`  [INFERRED]
  apps/api/app/services/taste_analysis.py → apps/api/app/routers/sessions.py
- `analyze_taste()` --calls--> `complete_session()`  [INFERRED]
  apps/api/app/services/taste_analysis.py → apps/api/app/routers/sessions.py

## Communities

### Community 0 - "Community 0"
Cohesion: 0.17
Nodes (16): BaseModel, ClipForTest, CompleteSessionResponse, CreateSessionResponse, FeedbackRequest, FeedbackResponse, RatingRequest, RatingResponse (+8 more)

### Community 1 - "Community 1"
Cohesion: 0.16
Nodes (13): Base, Base, get_session(), AudioClip, ClipRating, SessionFeedback, TasteProfile, TasteSession (+5 more)

### Community 2 - "Community 2"
Cohesion: 0.24
Nodes (15): RatingValue, SessionStatus, StrEnum, analyze_taste(), ClipSignal, _keywords(), _rank_traits(), RatedClip (+7 more)

### Community 3 - "Community 3"
Cohesion: 0.22
Nodes (10): get_clip(), list_audio_clips(), advance_session(), complete_session(), create_session(), _float_or_none(), get_session_state(), _load_session() (+2 more)

### Community 4 - "Community 4"
Cohesion: 0.44
Nodes (7): _diversity_score(), _normalized(), select_clip_queue(), SelectableClip, test_select_clip_queue_returns_all_when_catalog_smaller_than_requested(), test_select_clip_queue_returns_requested_count_without_duplicates(), test_select_clip_queue_spreads_genres_before_repeating()

### Community 5 - "Community 5"
Cohesion: 0.29
Nodes (5): BaseSettings, get_settings(), Application settings loaded from environment variables., Settings, create_app()

### Community 6 - "Community 6"
Cohesion: 0.33
Nodes (2): DummyDb, override_db()

### Community 7 - "Community 7"
Cohesion: 0.5
Nodes (2): DummyDb, override_db()

### Community 8 - "Community 8"
Cohesion: 0.83
Nodes (3): _check_float(), main(), validate()

### Community 9 - "Community 9"
Cohesion: 0.5
Nodes (2): get_profile_by_share_token(), get_result()

## Knowledge Gaps
- **1 isolated node(s):** `Application settings loaded from environment variables.`
  These have ≤1 connection - possible missing edges or undocumented components.
- **Thin community `Community 6`** (7 nodes): `test_sessions_api.py`, `DummyDb`, `override_db()`, `test_complete_session_creates_share_token_and_profile()`, `test_get_session_returns_next_clip()`, `test_post_rating_rejects_clip_outside_queue()`, `test_post_sessions_creates_queue()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 7`** (5 nodes): `test_results_feedback_api.py`, `DummyDb`, `override_db()`, `test_get_result_by_share_token()`, `test_post_feedback_returns_feedback_id()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.
- **Thin community `Community 9`** (4 nodes): `profiles.py`, `results.py`, `get_profile_by_share_token()`, `get_result()`
  Too small to be a meaningful cluster - may be noise or needs more connections extracted.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `complete_session()` connect `Community 3` to `Community 0`, `Community 1`, `Community 2`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Why does `create_session()` connect `Community 3` to `Community 0`, `Community 1`, `Community 4`?**
  _High betweenness centrality (0.139) - this node is a cross-community bridge._
- **Why does `RatingValue` connect `Community 2` to `Community 0`, `Community 3`, `Community 6`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `analyze_taste()` (e.g. with `test_analyze_taste_weights_positive_and_negative_numeric_traits()` and `test_analyze_taste_orders_avoid_traits_by_strongest_negative_signal()`) actually correct?**
  _`analyze_taste()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Are the 7 inferred relationships involving `complete_session()` (e.g. with `get_clip()` and `RatedClip`) actually correct?**
  _`complete_session()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Are the 6 inferred relationships involving `ClipSignal` (e.g. with `RatingValue` and `test_analyze_taste_weights_positive_and_negative_numeric_traits()`) actually correct?**
  _`ClipSignal` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Are the 6 inferred relationships involving `RatedClip` (e.g. with `RatingValue` and `test_analyze_taste_weights_positive_and_negative_numeric_traits()`) actually correct?**
  _`RatedClip` has 6 INFERRED edges - model-reasoned connections that need verification._