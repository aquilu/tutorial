import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture
def client():
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


@pytest.mark.asyncio
async def test_health(client):
    async with client as c:
        response = await c.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_create_game(client):
    async with client as c:
        response = await c.post("/api/games", json={
            "mode": "vs_ai",
            "player_name": "TestPlayer",
            "ai_level": 5,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "active"
        assert data["turn"] == "white"
        assert len(data["legal_moves"]) == 20


@pytest.mark.asyncio
async def test_get_game(client):
    async with client as c:
        create_resp = await c.post("/api/games", json={
            "mode": "vs_ai",
            "player_name": "TestPlayer",
        })
        game_id = create_resp.json()["id"]

        response = await c.get(f"/api/games/{game_id}")
        assert response.status_code == 200
        assert response.json()["id"] == game_id


@pytest.mark.asyncio
async def test_make_move(client):
    async with client as c:
        create_resp = await c.post("/api/games", json={
            "mode": "pvp",
            "player_name": "TestPlayer",
        })
        game_id = create_resp.json()["id"]

        # Join as second player to activate
        await c.post(f"/api/games/{game_id}/join?player_name=Player2")

        response = await c.post(f"/api/games/{game_id}/move", json={
            "from_square": "e2",
            "to_square": "e4",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"]


@pytest.mark.asyncio
async def test_invalid_move(client):
    async with client as c:
        create_resp = await c.post("/api/games", json={
            "mode": "pvp",
            "player_name": "TestPlayer",
        })
        game_id = create_resp.json()["id"]
        await c.post(f"/api/games/{game_id}/join?player_name=Player2")

        response = await c.post(f"/api/games/{game_id}/move", json={
            "from_square": "e2",
            "to_square": "e5",
        })
        data = response.json()
        assert not data["success"]


@pytest.mark.asyncio
async def test_game_not_found(client):
    async with client as c:
        response = await c.get("/api/games/nonexistent")
        assert response.status_code == 404


@pytest.mark.asyncio
async def test_resign(client):
    async with client as c:
        create_resp = await c.post("/api/games", json={
            "mode": "vs_ai",
            "player_name": "TestPlayer",
        })
        game_id = create_resp.json()["id"]

        response = await c.post(f"/api/games/{game_id}/resign")
        assert response.status_code == 200
        assert response.json()["status"] == "resigned"
