export type RatingValue = "love" | "like" | "dislike" | "skip";

export interface CreateSessionResponse {
  session_id: string;
  clip_count: number;
  test_url?: string;
}

export interface ClipForTest {
  id: string;
  audio_url: string;
  duration_seconds: number;
}

export interface SessionStateResponse {
  session_id: string;
  status: "started" | "completed" | "abandoned";
  current_index: number;
  clip_count: number;
  completed_count?: number;
  next_clip: ClipForTest | null;
}

export interface RatingRequest {
  clip_id: string;
  rating: RatingValue;
  listen_duration_ms: number;
}

export interface RatingResponse {
  ok: boolean;
  current_index: number;
  clip_count: number;
  completed: boolean;
  next_clip?: ClipForTest | null;
}

export interface CompleteSessionResponse {
  session_id: string;
  share_token: string;
  result_url: string;
}

export interface FeedbackRequest {
  accuracy_score?: number;
  learned_keywords?: boolean;
  wants_to_search?: boolean;
  test_length?: "too_short" | "good" | "too_long";
  free_text?: string;
}
