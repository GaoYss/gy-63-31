from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Fruit Member Management API"
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    store_type: str = "memory"
    seed_dataset: str = "demo"
    data_file: str = "data.json"
    data_dir: str = "app/data"
    auto_save: bool = True

    model_config = SettingsConfigDict(env_prefix="FRUIT_")


settings = Settings()
