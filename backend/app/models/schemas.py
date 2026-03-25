from pydantic import BaseModel
from typing import Optional
from app.models.game import GameStatus, GameMode


class CreateGameRequest(BaseModel):
    mode: GameMode = GameMode.VS_AI
    player_name: str = "Player"
    ai_level: int = 10


class MakeMoveRequest(BaseModel):
    from_square: str
    to_square: str
    promotion: Optional[str] = None


class GameState(BaseModel):
    id: str
    fen: str
    pgn: str
    status: GameStatus
    mode: GameMode
    turn: str
    is_check: bool
    is_checkmate: bool
    is_stalemate: bool
    is_draw: bool
    legal_moves: list[str]
    move_history: list[dict]
    white_player: Optional[str] = None
    black_player: Optional[str] = None
    evaluation: Optional[float] = None
    last_move: Optional[dict] = None


class MoveResult(BaseModel):
    success: bool
    game_state: GameState
    ai_move: Optional[dict] = None
    error: Optional[str] = None


class HintResponse(BaseModel):
    best_move: str
    evaluation: float
    mate_in: Optional[int] = None


class AnalysisResponse(BaseModel):
    moves: list[dict]
    summary: dict
