import csv
import subprocess
import sys
from pathlib import Path


def test_clip_metadata_validator_accepts_seed_file() -> None:
    repo_root = Path(__file__).resolve().parents[4]
    result = subprocess.run(
        [
            sys.executable,
            str(repo_root / "scripts" / "validate_clip_metadata.py"),
            str(repo_root / "supabase" / "seed" / "audio_clips_seed.csv"),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "valid clips" in result.stdout


def test_seed_file_lists_at_least_36_generation_targets() -> None:
    repo_root = Path(__file__).resolve().parents[4]
    seed_path = repo_root / "supabase" / "seed" / "audio_clips_seed.csv"

    with seed_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) >= 36
    assert all(row["audio_url"].startswith("pending://") for row in rows)
    assert all(row["generation_prompt"].strip() for row in rows)
