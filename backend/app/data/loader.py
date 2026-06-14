import json
import os
from datetime import date
from pathlib import Path
from typing import Any

from app.core.config import settings


def _parse_dates(data: dict[str, Any]) -> dict[str, Any]:
    for key, value in data.items():
        if isinstance(value, dict):
            data[key] = _parse_dates(value)
        elif isinstance(value, list):
            data[key] = [_parse_dates(item) if isinstance(item, dict) else item for item in value]
        elif key in ("start_date", "end_date", "pickup_date") and isinstance(value, str):
            try:
                data[key] = date.fromisoformat(value)
            except ValueError:
                pass
    return data


def list_available_datasets() -> list[str]:
    seeds_dir = Path(settings.data_dir) / "seeds"
    if not seeds_dir.exists():
        return []
    return [f.stem for f in seeds_dir.glob("*.json")]


def load_seed_data(dataset: str | None = None) -> dict[str, Any]:
    dataset = dataset or settings.seed_dataset
    seeds_dir = Path(settings.data_dir) / "seeds"
    seed_file = seeds_dir / f"{dataset}.json"

    if not seed_file.exists():
        available = list_available_datasets()
        raise FileNotFoundError(
            f"Seed dataset '{dataset}' not found. Available datasets: {available}"
        )

    with open(seed_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    data = _parse_dates(data)

    levels = {int(k): v for k, v in data.get("levels", {}).items()}
    members = {int(k): v for k, v in data.get("members", {}).items()}
    rewards = {int(k): v for k, v in data.get("rewards", {}).items()}
    presales = {int(k): v for k, v in data.get("presales", {}).items()}
    fruits = {int(k): v for k, v in data.get("fruits", {}).items()}
    point_records = data.get("point_records", [])
    presale_orders = data.get("presale_orders", [])

    return {
        "levels": levels,
        "members": members,
        "rewards": rewards,
        "presales": presales,
        "fruits": fruits,
        "point_records": point_records,
        "presale_orders": presale_orders,
    }


def convert_dates_to_iso(data: dict[str, Any]) -> dict[str, Any]:
    result = {}
    for key, value in data.items():
        if isinstance(value, dict):
            result[key] = convert_dates_to_iso(value)
        elif isinstance(value, list):
            result[key] = [
                convert_dates_to_iso(item) if isinstance(item, dict) else item
                for item in value
            ]
        elif isinstance(value, date):
            result[key] = value.isoformat()
        else:
            result[key] = value
    return result


def dump_for_json(data: dict[str, Any]) -> dict[str, Any]:
    result = {}
    for key, bucket in data.items():
        if isinstance(bucket, dict):
            result[key] = {str(k): v for k, v in bucket.items()}
        else:
            result[key] = bucket
    return convert_dates_to_iso(result)
