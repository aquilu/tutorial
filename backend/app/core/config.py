from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://chess:chess123@localhost:5432/chessdb"
    redis_url: str = "redis://localhost:6379/0"
    stockfish_path: str = "/usr/games/stockfish"
    cors_origins: str = "http://localhost:5173"
    secret_key: str = "change-me-in-production"

    class Config:
        env_file = ".env"


settings = Settings()
