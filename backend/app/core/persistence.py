from functools import wraps
from typing import Any, Callable

from app.core.config import settings
from app.core.store import JsonFileStore, store


def auto_save(func: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        result = func(*args, **kwargs)
        if settings.auto_save and isinstance(store, JsonFileStore):
            store.save()
        return result

    return wrapper


def try_save() -> None:
    if settings.auto_save and isinstance(store, JsonFileStore):
        store.save()
