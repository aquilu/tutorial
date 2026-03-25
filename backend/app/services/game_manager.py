import chess
import uuid
from typing import Optional

from app.models.game import GameStatus, GameMode
from app.models.schemas import GameState, CreateGameRequest


class GameInstance:
    """In-memory representation of an active game."""

    def __init__(self, game_id: str, mode: GameMode, ai_level: int = 10,
                 white_player: Optional[str] = None, black_player: Optional[str] = None):
        self.id = game_id
        self.board = chess.Board()
        self.mode = mode
        self.ai_level = ai_level
        self.status = GameStatus.ACTIVE
        self.white_player = white_player
        self.black_player = black_player
        self.move_history: list[dict] = []

    def make_move(self, from_sq: str, to_sq: str, promotion: Optional[str] = None) -> dict:
        from_square = chess.parse_square(from_sq)
        to_square = chess.parse_square(to_sq)

        promo_piece = None
        if promotion:
            promo_map = {"q": chess.QUEEN, "r": chess.ROOK, "b": chess.BISHOP, "n": chess.KNIGHT}
            promo_piece = promo_map.get(promotion.lower())

        move = chess.Move(from_square, to_square, promotion=promo_piece)

        if move not in self.board.legal_moves:
            return {"success": False, "error": "Illegal move"}

        san = self.board.san(move)
        self.board.push(move)

        move_data = {
            "number": len(self.move_history) + 1,
            "san": san,
            "uci": move.uci(),
            "from": from_sq,
            "to": to_sq,
            "fen": self.board.fen(),
        }
        self.move_history.append(move_data)

        self._update_status()
        return {"success": True, "move": move_data}

    def apply_ai_move(self, uci_str: str) -> dict:
        move = chess.Move.from_uci(uci_str)
        san = self.board.san(move)
        self.board.push(move)

        move_data = {
            "number": len(self.move_history) + 1,
            "san": san,
            "uci": uci_str,
            "from": chess.square_name(move.from_square),
            "to": chess.square_name(move.to_square),
            "fen": self.board.fen(),
        }
        self.move_history.append(move_data)
        self._update_status()
        return move_data

    def _update_status(self):
        if self.board.is_checkmate():
            self.status = GameStatus.CHECKMATE
        elif self.board.is_stalemate():
            self.status = GameStatus.STALEMATE
        elif self.board.is_insufficient_material() or self.board.is_fifty_moves() or self.board.is_repetition():
            self.status = GameStatus.DRAW

    def get_state(self) -> GameState:
        legal_moves = [m.uci() for m in self.board.legal_moves]
        last_move = self.move_history[-1] if self.move_history else None

        return GameState(
            id=self.id,
            fen=self.board.fen(),
            pgn=self._generate_pgn(),
            status=self.status,
            mode=self.mode,
            turn="white" if self.board.turn == chess.WHITE else "black",
            is_check=self.board.is_check(),
            is_checkmate=self.board.is_checkmate(),
            is_stalemate=self.board.is_stalemate(),
            is_draw=self.board.is_insufficient_material() or self.board.is_fifty_moves(),
            legal_moves=legal_moves,
            move_history=self.move_history,
            white_player=self.white_player,
            black_player=self.black_player,
            last_move=last_move,
        )

    def _generate_pgn(self) -> str:
        moves = []
        for i, m in enumerate(self.move_history):
            if i % 2 == 0:
                moves.append(f"{i // 2 + 1}. {m['san']}")
            else:
                moves.append(m["san"])
        return " ".join(moves)


class GameManager:
    """Manages all active game instances."""

    def __init__(self):
        self.games: dict[str, GameInstance] = {}

    def create_game(self, request: CreateGameRequest) -> GameInstance:
        game_id = str(uuid.uuid4())

        if request.mode == GameMode.VS_AI:
            game = GameInstance(
                game_id=game_id,
                mode=request.mode,
                ai_level=request.ai_level,
                white_player=request.player_name,
                black_player="Stockfish",
            )
            game.status = GameStatus.ACTIVE
        else:
            game = GameInstance(
                game_id=game_id,
                mode=request.mode,
                white_player=request.player_name,
            )
            game.status = GameStatus.WAITING

        self.games[game_id] = game
        return game

    def get_game(self, game_id: str) -> Optional[GameInstance]:
        return self.games.get(game_id)

    def join_game(self, game_id: str, player_name: str) -> Optional[GameInstance]:
        game = self.games.get(game_id)
        if game and game.status == GameStatus.WAITING and game.mode == GameMode.PVP:
            game.black_player = player_name
            game.status = GameStatus.ACTIVE
            return game
        return None

    def remove_game(self, game_id: str):
        self.games.pop(game_id, None)

    def list_waiting_games(self) -> list[dict]:
        return [
            {"id": g.id, "white_player": g.white_player, "mode": g.mode.value}
            for g in self.games.values()
            if g.status == GameStatus.WAITING
        ]


game_manager = GameManager()
