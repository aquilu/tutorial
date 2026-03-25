import chess
import chess.engine
import chess.pgn
import io
import logging
from typing import Optional

from app.core.config import settings

logger = logging.getLogger(__name__)


class ChessEngineService:
    """Manages Stockfish engine for AI moves and analysis."""

    def __init__(self):
        self._engine: Optional[chess.engine.SimpleEngine] = None

    def _get_engine(self) -> chess.engine.SimpleEngine:
        if self._engine is None:
            try:
                self._engine = chess.engine.SimpleEngine.popen_uci(settings.stockfish_path)
            except Exception as e:
                logger.error(f"Failed to start Stockfish: {e}")
                raise RuntimeError(
                    "Stockfish not available. Install it or set STOCKFISH_PATH."
                )
        return self._engine

    def close(self):
        if self._engine:
            self._engine.quit()
            self._engine = None

    def get_best_move(self, fen: str, depth: int = 10) -> dict:
        engine = self._get_engine()
        board = chess.Board(fen)

        result = engine.play(board, chess.engine.Limit(depth=depth))
        info = engine.analyse(board, chess.engine.Limit(depth=depth))

        score = info["score"].relative
        evaluation = score.score(mate_score=10000) / 100.0 if score.score(mate_score=10000) is not None else 0

        move = result.move
        san = board.san(move)

        return {
            "uci": move.uci(),
            "san": san,
            "from": chess.square_name(move.from_square),
            "to": chess.square_name(move.to_square),
            "evaluation": evaluation,
            "mate_in": score.mate() if score.is_mate() else None,
        }

    def get_hint(self, fen: str, depth: int = 15) -> dict:
        return self.get_best_move(fen, depth)

    def evaluate_position(self, fen: str, depth: int = 15) -> float:
        engine = self._get_engine()
        board = chess.Board(fen)
        info = engine.analyse(board, chess.engine.Limit(depth=depth))
        score = info["score"].relative
        return score.score(mate_score=10000) / 100.0 if score.score(mate_score=10000) is not None else 0

    def analyze_game(self, pgn_str: str, depth: int = 15) -> list[dict]:
        """Analyze all moves in a game for post-game review."""
        engine = self._get_engine()

        game = chess.pgn.read_game(io.StringIO(pgn_str))
        if not game:
            return []

        analysis = []
        board = game.board()
        prev_eval = 0.0

        for i, move in enumerate(game.mainline_moves()):
            info = engine.analyse(board, chess.engine.Limit(depth=depth))
            score = info["score"].white()
            current_eval = score.score(mate_score=10000) / 100.0 if score.score(mate_score=10000) is not None else 0

            # Classify move quality
            eval_diff = abs(current_eval - prev_eval)
            if board.turn == chess.WHITE:
                eval_change = prev_eval - current_eval
            else:
                eval_change = current_eval - prev_eval

            classification = "good"
            if eval_change > 3.0:
                classification = "blunder"
            elif eval_change > 1.5:
                classification = "mistake"
            elif eval_change > 0.5:
                classification = "inaccuracy"
            elif eval_change < -0.3:
                classification = "excellent"

            san = board.san(move)
            analysis.append({
                "move_number": i + 1,
                "san": san,
                "uci": move.uci(),
                "evaluation": current_eval,
                "classification": classification,
                "eval_change": round(eval_change, 2),
            })

            board.push(move)
            prev_eval = current_eval

        return analysis


engine_service = ChessEngineService()
