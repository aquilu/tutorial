import uuid
from datetime import datetime

from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Float, Text, Enum as SAEnum
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class GameStatus(str, enum.Enum):
    WAITING = "waiting"
    ACTIVE = "active"
    CHECKMATE = "checkmate"
    STALEMATE = "stalemate"
    DRAW = "draw"
    RESIGNED = "resigned"
    TIMEOUT = "timeout"


class GameMode(str, enum.Enum):
    PVP = "pvp"
    VS_AI = "vs_ai"


class Player(Base):
    __tablename__ = "players"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(50), unique=True, nullable=False)
    elo = Column(Integer, default=1200)
    created_at = Column(DateTime, default=datetime.utcnow)


class Game(Base):
    __tablename__ = "games"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    white_player_id = Column(String, ForeignKey("players.id"), nullable=True)
    black_player_id = Column(String, ForeignKey("players.id"), nullable=True)
    status = Column(SAEnum(GameStatus), default=GameStatus.WAITING)
    mode = Column(SAEnum(GameMode), default=GameMode.VS_AI)
    fen = Column(String(100), default="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
    pgn = Column(Text, default="")
    ai_level = Column(Integer, default=10)
    result = Column(String(10), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    white_player = relationship("Player", foreign_keys=[white_player_id])
    black_player = relationship("Player", foreign_keys=[black_player_id])
    moves = relationship("Move", back_populates="game", order_by="Move.move_number")


class Move(Base):
    __tablename__ = "moves"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    game_id = Column(String, ForeignKey("games.id"), nullable=False)
    move_number = Column(Integer, nullable=False)
    san = Column(String(10), nullable=False)
    uci = Column(String(10), nullable=False)
    fen_after = Column(String(100), nullable=False)
    evaluation = Column(Float, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

    game = relationship("Game", back_populates="moves")
