from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://spp_user:spp_pass@postgres:5432/spp_db"
    redis_url: str = "redis://redis:6379/0"
    redis_ttl_seconds: int = 3600
    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]


settings = Settings()
