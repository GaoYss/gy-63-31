from pydantic import BaseModel, Field


class StoreStatus(BaseModel):
    store_type: str
    seed_dataset: str
    data_file: str | None
    auto_save: bool
    counts: dict[str, int]


class ResetRequest(BaseModel):
    dataset: str | None = Field(
        default=None, description="要加载的种子数据集名称，不填则使用当前配置的数据集"
    )


class StoreInfo(BaseModel):
    store_type: str
    seed_dataset: str
    available_datasets: list[str]
    data_file: str | None
    auto_save: bool
