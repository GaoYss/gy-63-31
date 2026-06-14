from app.core.config import settings
from app.core.store import JsonFileStore, MemoryStore, create_store, store
from app.data.loader import list_available_datasets
from app.modules.admin.models import ResetRequest, StoreInfo, StoreStatus


def _get_store_type_str() -> str:
    if isinstance(store, JsonFileStore):
        return "json"
    return "memory"


def get_store_status() -> StoreStatus:
    data_file = None
    auto_save = False

    if isinstance(store, JsonFileStore):
        data_file = str(store._data_path())
        auto_save = store._auto_save

    counts = {
        "levels": len(store.levels),
        "members": len(store.members),
        "rewards": len(store.rewards),
        "presales": len(store.presales),
        "fruits": len(store.fruits),
        "point_records": len(store.point_records),
        "presale_orders": len(store.presale_orders),
    }

    return StoreStatus(
        store_type=_get_store_type_str(),
        seed_dataset=getattr(store, "_dataset", settings.seed_dataset),
        data_file=data_file,
        auto_save=auto_save,
        counts=counts,
    )


def get_store_info() -> StoreInfo:
    data_file = None
    auto_save = False

    if isinstance(store, JsonFileStore):
        data_file = str(store._data_path())
        auto_save = store._auto_save

    return StoreInfo(
        store_type=_get_store_type_str(),
        seed_dataset=getattr(store, "_dataset", settings.seed_dataset),
        available_datasets=list_available_datasets(),
        data_file=data_file,
        auto_save=auto_save,
    )


def reset_data(payload: ResetRequest) -> StoreStatus:
    store.reset(dataset=payload.dataset)
    return get_store_status()


def save_data() -> StoreStatus:
    store.save()
    return get_store_status()


def switch_store_type(
    new_type: str, dataset: str | None = None, data_file: str | None = None
) -> StoreInfo:
    from app.core import store as store_module

    store_module.store = create_store(
        store_type=new_type, dataset=dataset, data_file=data_file
    )

    global store
    store = store_module.store

    return get_store_info()
