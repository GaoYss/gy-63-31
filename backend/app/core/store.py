import json
import os
import threading
from abc import ABC, abstractmethod
from datetime import date
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.data.loader import dump_for_json, load_seed_data


class BaseStore(ABC):
    levels: dict[int, dict]
    members: dict[int, dict]
    rewards: dict[int, dict]
    presales: dict[int, dict]
    fruits: dict[int, dict]
    point_records: list[dict]
    presale_orders: list[dict]

    @abstractmethod
    def load(self) -> None: ...

    @abstractmethod
    def save(self) -> None: ...

    @abstractmethod
    def reset(self, dataset: str | None = None) -> None: ...

    def next_id(self, bucket: dict[int, dict]) -> int:
        return max(bucket.keys(), default=0) + 1

    def next_record_id(self) -> int:
        return len(self.point_records) + 1

    def next_order_id(self) -> int:
        return len(self.presale_orders) + 1


class MemoryStore(BaseStore):
    def __init__(self, dataset: str | None = None) -> None:
        self._dataset = dataset or settings.seed_dataset
        self.load()

    def load(self) -> None:
        data = load_seed_data(self._dataset)
        self.levels = data["levels"]
        self.members = data["members"]
        self.rewards = data["rewards"]
        self.presales = data["presales"]
        self.fruits = data["fruits"]
        self.point_records = data["point_records"]
        self.presale_orders = data["presale_orders"]

    def save(self) -> None:
        pass

    def reset(self, dataset: str | None = None) -> None:
        if dataset:
            self._dataset = dataset
        self.load()


class JsonFileStore(BaseStore):
    def __init__(
        self,
        data_file: str | None = None,
        dataset: str | None = None,
        auto_save: bool | None = None,
    ) -> None:
        self._data_file = Path(data_file or settings.data_file)
        self._dataset = dataset or settings.seed_dataset
        self._auto_save = auto_save if auto_save is not None else settings.auto_save
        self._lock = threading.Lock()
        self.load()

    def _data_path(self) -> Path:
        if self._data_file.is_absolute():
            return self._data_file
        return Path(settings.data_dir) / self._data_file

    def load(self) -> None:
        data_path = self._data_path()
        if data_path.exists():
            with self._lock:
                with open(data_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                data = self._parse_dates(data)
                self.levels = {int(k): v for k, v in data.get("levels", {}).items()}
                self.members = {int(k): v for k, v in data.get("members", {}).items()}
                self.rewards = {int(k): v for k, v in data.get("rewards", {}).items()}
                self.presales = {int(k): v for k, v in data.get("presales", {}).items()}
                self.fruits = {int(k): v for k, v in data.get("fruits", {}).items()}
                self.point_records = data.get("point_records", [])
                self.presale_orders = data.get("presale_orders", [])
        else:
            data = load_seed_data(self._dataset)
            self.levels = data["levels"]
            self.members = data["members"]
            self.rewards = data["rewards"]
            self.presales = data["presales"]
            self.fruits = data["fruits"]
            self.point_records = data["point_records"]
            self.presale_orders = data["presale_orders"]
            if self._auto_save:
                self.save()

    def _parse_dates(self, data: dict[str, Any]) -> dict[str, Any]:
        for key, value in data.items():
            if isinstance(value, dict):
                data[key] = self._parse_dates(value)
            elif isinstance(value, list):
                data[key] = [
                    self._parse_dates(item) if isinstance(item, dict) else item
                    for item in value
                ]
            elif key in ("start_date", "end_date", "pickup_date") and isinstance(
                value, str
            ):
                try:
                    data[key] = date.fromisoformat(value)
                except ValueError:
                    pass
        return data

    def save(self) -> None:
        data_path = self._data_path()
        data_path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            data = {
                "levels": self.levels,
                "members": self.members,
                "rewards": self.rewards,
                "presales": self.presales,
                "fruits": self.fruits,
                "point_records": self.point_records,
                "presale_orders": self.presale_orders,
            }
            with open(data_path, "w", encoding="utf-8") as f:
                json.dump(dump_for_json(data), f, ensure_ascii=False, indent=2)

    def reset(self, dataset: str | None = None) -> None:
        if dataset:
            self._dataset = dataset
        data = load_seed_data(self._dataset)
        self.levels = data["levels"]
        self.members = data["members"]
        self.rewards = data["rewards"]
        self.presales = data["presales"]
        self.fruits = data["fruits"]
        self.point_records = data["point_records"]
        self.presale_orders = data["presale_orders"]
        if self._auto_save:
            data_path = self._data_path()
            if data_path.exists():
                data_path.unlink()
            self.save()


def create_store(
    store_type: str | None = None,
    dataset: str | None = None,
    data_file: str | None = None,
    auto_save: bool | None = None,
) -> BaseStore:
    store_type = store_type or settings.store_type
    if store_type == "memory":
        return MemoryStore(dataset=dataset)
    elif store_type == "json":
        return JsonFileStore(dataset=dataset, data_file=data_file, auto_save=auto_save)
    else:
        raise ValueError(
            f"Unknown store type: {store_type}. Available types: 'memory', 'json'"
        )


store = create_store()
