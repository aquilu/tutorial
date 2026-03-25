import logging
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect

from app.models.schemas import (
    CreateGameRequest, MakeMoveRequest, GameState,
    MoveResult, HintResponse, AnalysisResponse,
)
from app.models.game import GameMode, GameStatus
from app.services.game_manager import game_manager
from app.services.engine import engine_service
from app.websockets.manager import ws_manager

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/games", response_model=GameState)
async def create_game(request: CreateGameRequest):
    game = game_manager.create_game(request)
    return game.get_state()


@router.get("/games/{game_id}", response_model=GameState)
async def get_game(game_id: str):
    game = game_manager.get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return game.get_state()


@router.post("/games/{game_id}/move", response_model=MoveResult)
async def make_move(game_id: str, request: MakeMoveRequest):
    game = game_manager.get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    if game.status not in (GameStatus.ACTIVE,):
        raise HTTPException(status_code=400, detail=f"Game is {game.status.value}")

    result = game.make_move(request.from_square, request.to_square, request.promotion)
    if not result["success"]:
        return MoveResult(success=False, game_state=game.get_state(), error=result["error"])

    # Broadcast move to other players
    await ws_manager.send_move(game_id, result["move"])

    ai_move = None
    # If vs AI and game is still active, get AI response
    if game.mode == GameMode.VS_AI and game.status == GameStatus.ACTIVE:
        try:
            ai_result = engine_service.get_best_move(game.board.fen(), depth=game.ai_level)
            ai_move_data = game.apply_ai_move(ai_result["uci"])
            ai_move = {**ai_move_data, "evaluation": ai_result["evaluation"]}
            await ws_manager.send_move(game_id, ai_move)
        except Exception as e:
            logger.warning(f"Stockfish error: {e}")

    state = game.get_state()
    await ws_manager.send_game_state(game_id, state.model_dump())
    return MoveResult(success=True, game_state=state, ai_move=ai_move)


@router.post("/games/{game_id}/join", response_model=GameState)
async def join_game(game_id: str, player_name: str = "Player 2"):
    game = game_manager.join_game(game_id, player_name)
    if not game:
        raise HTTPException(status_code=400, detail="Cannot join game")

    state = game.get_state()
    await ws_manager.send_game_state(game_id, state.model_dump())
    return state


@router.get("/games/{game_id}/hint", response_model=HintResponse)
async def get_hint(game_id: str):
    game = game_manager.get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    try:
        hint = engine_service.get_hint(game.board.fen())
        return HintResponse(
            best_move=hint["san"],
            evaluation=hint["evaluation"],
            mate_in=hint.get("mate_in"),
        )
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/games/{game_id}/analyze", response_model=AnalysisResponse)
async def analyze_game(game_id: str):
    game = game_manager.get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")

    pgn = game.get_state().pgn
    if not pgn:
        raise HTTPException(status_code=400, detail="No moves to analyze")

    try:
        # Build a proper PGN string
        full_pgn = f'[Event "Game"]\n[Result "*"]\n\n{pgn} *'
        moves_analysis = engine_service.analyze_game(full_pgn)

        blunders = sum(1 for m in moves_analysis if m["classification"] == "blunder")
        mistakes = sum(1 for m in moves_analysis if m["classification"] == "mistake")
        inaccuracies = sum(1 for m in moves_analysis if m["classification"] == "inaccuracy")

        return AnalysisResponse(
            moves=moves_analysis,
            summary={
                "total_moves": len(moves_analysis),
                "blunders": blunders,
                "mistakes": mistakes,
                "inaccuracies": inaccuracies,
            },
        )
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/games/waiting/list")
async def list_waiting_games():
    return game_manager.list_waiting_games()


@router.post("/games/{game_id}/resign")
async def resign_game(game_id: str):
    game = game_manager.get_game(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    game.status = GameStatus.RESIGNED
    state = game.get_state()
    await ws_manager.send_game_state(game_id, state.model_dump())
    return state


# WebSocket endpoint
@router.websocket("/ws/{game_id}/{player_id}")
async def websocket_endpoint(websocket: WebSocket, game_id: str, player_id: str):
    await ws_manager.connect(websocket, game_id, player_id)
    try:
        # Send current state on connect
        game = game_manager.get_game(game_id)
        if game:
            await websocket.send_json({
                "type": "game_state",
                "data": game.get_state().model_dump(),
            })

        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "move":
                game = game_manager.get_game(game_id)
                if not game:
                    continue

                result = game.make_move(
                    data["from"], data["to"], data.get("promotion")
                )

                if result["success"]:
                    await ws_manager.broadcast_to_game(game_id, {
                        "type": "move",
                        "data": result["move"],
                    })

                    if game.mode == GameMode.VS_AI and game.status == GameStatus.ACTIVE:
                        try:
                            ai_result = engine_service.get_best_move(
                                game.board.fen(), depth=game.ai_level
                            )
                            ai_move = game.apply_ai_move(ai_result["uci"])
                            await ws_manager.broadcast_to_game(game_id, {
                                "type": "move",
                                "data": {**ai_move, "evaluation": ai_result["evaluation"]},
                            })
                        except RuntimeError:
                            pass

                    await ws_manager.send_game_state(
                        game_id, game.get_state().model_dump()
                    )
                else:
                    await ws_manager.send_to_player(game_id, player_id, {
                        "type": "error",
                        "data": {"message": result["error"]},
                    })

    except WebSocketDisconnect:
        ws_manager.disconnect(game_id, player_id)
        await ws_manager.broadcast_to_game(game_id, {
            "type": "player_disconnected",
            "data": {"player_id": player_id},
        })
