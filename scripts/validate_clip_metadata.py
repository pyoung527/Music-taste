#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

REQUIRED_COLUMNS = [
    "title",
    "audio_url",
    "source_type",
    "duration_seconds",
    "bpm",
    "energy",
    "valence",
    "danceability",
    "acousticness",
    "electronicness",
    "organicness",
    "vocal_type",
    "instrument_tags",
    "genre_tags",
    "mood_tags",
    "texture_tags",
    "map_x",
    "map_y",
    "license",
    "source_url",
    "generation_prompt",
]
SOURCE_TYPES = {"ai_generated", "royalty_free", "creative_commons", "internal"}
ZERO_ONE_FIELDS = [
    "energy",
    "valence",
    "danceability",
    "acousticness",
    "electronicness",
    "organicness",
]


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing_columns = [column for column in REQUIRED_COLUMNS if column not in (reader.fieldnames or [])]
        if missing_columns:
            return [f"missing columns: {', '.join(missing_columns)}"]

        for line_number, row in enumerate(reader, start=2):
            for column in REQUIRED_COLUMNS:
                if row[column] is None or row[column].strip() == "":
                    errors.append(f"line {line_number}: {column} is required")
            if row["source_type"] and row["source_type"] not in SOURCE_TYPES:
                errors.append(f"line {line_number}: invalid source_type {row['source_type']}")
            _check_float(errors, line_number, row, "duration_seconds", minimum=1, maximum=30)
            _check_float(errors, line_number, row, "bpm", minimum=40, maximum=220)
            _check_float(errors, line_number, row, "map_x", minimum=-1, maximum=1)
            _check_float(errors, line_number, row, "map_y", minimum=-1, maximum=1)
            for field in ZERO_ONE_FIELDS:
                _check_float(errors, line_number, row, field, minimum=0, maximum=1)
    return errors


def _check_float(
    errors: list[str],
    line_number: int,
    row: dict[str, str],
    field: str,
    *,
    minimum: float,
    maximum: float,
) -> None:
    try:
        value = float(row[field])
    except ValueError:
        errors.append(f"line {line_number}: {field} must be numeric")
        return
    if not minimum <= value <= maximum:
        errors.append(f"line {line_number}: {field} must be between {minimum} and {maximum}")


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_clip_metadata.py <audio_clips_seed.csv>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    errors = validate(path)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    with path.open(newline="", encoding="utf-8") as handle:
        count = sum(1 for _ in csv.DictReader(handle))
    print(f"{count} valid clips in {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
