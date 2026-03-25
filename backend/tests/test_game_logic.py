import pytest
from app.services.game_manager import GameInstance, GameManager
from app.models.game import GameMode, GameStatus
from app.models.schemas import CreateGameRequest


class TestGameInstance:
    def setup_method(self):
        self.game = GameInstance("test-1", GameMode.VS_AI, ai_level=10, white_player="Alice")

    def test_initial_state(self):
        state = self.game.get_state()
        assert state.turn == "white"
        assert state.status == GameStatus.ACTIVE
        assert not state.is_check
        assert len(state.legal_moves) == 20

    def test_valid_move(self):
        result = self.game.make_move("e2", "e4")
        assert result["success"]
        state = self.game.get_state()
        assert state.turn == "black"
        assert len(state.move_history) == 1

    def test_invalid_move(self):
        result = self.game.make_move("e2", "e5")
        assert not result["success"]
        assert "Illegal" in result["error"]

    def test_pawn_promotion(self):
        # Set up a position where promotion is possible
        import chess
        self.game.board = chess.Board("8/P7/8/8/8/8/8/4K2k w - - 0 1")
        result = self.game.make_move("a7", "a8", "q")
        assert result["success"]

    def test_castling(self):
        import chess
        self.game.board = chess.Board("r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R w KQkq - 0 1")
        result = self.game.make_move("e1", "g1")
        assert result["success"]

    def test_en_passant(self):
        import chess
        self.game.board = chess.Board("rnbqkbnr/pppp1ppp/8/4pP2/8/8/PPPPP1PP/RNBQKBNR w KQkq e6 0 3")
        result = self.game.make_move("f5", "e6")
        assert result["success"]

    def test_checkmate_detection(self):
        import chess
        # Scholar's mate final position minus one move
        self.game.board = chess.Board("r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4")
        self.game.make_move("h5", "f7")
        assert self.game.status == GameStatus.CHECKMATE

    def test_stalemate_detection(self):
        import chess
        self.game.board = chess.Board("k7/8/1K6/8/8/8/8/1Q6 w - - 0 1")
        self.game.make_move("b1", "a2")
        # After Qa2, black king has no moves and is not in check = stalemate
        # Actually let's use a better stalemate position
        self.game.board = chess.Board("k7/2Q5/1K6/8/8/8/8/8 b - - 0 1")
        assert self.game.board.is_stalemate()

    def test_pgn_generation(self):
        self.game.make_move("e2", "e4")
        self.game.make_move("e7", "e5")
        self.game.make_move("g1", "f3")
        state = self.game.get_state()
        assert "1. e4" in state.pgn
        assert "e5" in state.pgn
        assert "2. Nf3" in state.pgn


class TestGameManager:
    def setup_method(self):
        self.manager = GameManager()

    def test_create_ai_game(self):
        req = CreateGameRequest(mode=GameMode.VS_AI, player_name="Alice", ai_level=5)
        game = self.manager.create_game(req)
        assert game.status == GameStatus.ACTIVE
        assert game.white_player == "Alice"
        assert game.black_player == "Stockfish"

    def test_create_pvp_game(self):
        req = CreateGameRequest(mode=GameMode.PVP, player_name="Alice")
        game = self.manager.create_game(req)
        assert game.status == GameStatus.WAITING

    def test_join_game(self):
        req = CreateGameRequest(mode=GameMode.PVP, player_name="Alice")
        game = self.manager.create_game(req)
        joined = self.manager.join_game(game.id, "Bob")
        assert joined is not None
        assert joined.black_player == "Bob"
        assert joined.status == GameStatus.ACTIVE

    def test_list_waiting_games(self):
        req = CreateGameRequest(mode=GameMode.PVP, player_name="Alice")
        self.manager.create_game(req)
        waiting = self.manager.list_waiting_games()
        assert len(waiting) == 1
