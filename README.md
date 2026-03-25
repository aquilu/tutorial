<div align="center">

# ♟ ChessMaster Platform

**Your own personal chess arena — self-hosted, AI-powered, real-time.**

Play. Analyze. Dominate. No cloud required.

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)](https://react.dev/)
[![Stockfish](https://img.shields.io/badge/Stockfish_17-333?style=flat&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAzMiAzMiI+PHRleHQgeT0iMjgiIGZvbnQtc2l6ZT0iMjgiPuKZnjwvdGV4dD48L3N2Zz4=&logoColor=white)](https://stockfishchess.org/)
[![WebSocket](https://img.shields.io/badge/WebSocket-Real--time-blue?style=flat)](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat&logo=docker&logoColor=white)](https://docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## ⚡ TL;DR

```bash
# Clone & run everything in one shot
git clone git@github.com:aquilu/tutorial.git && cd tutorial

# Option A: Docker (recommended)
docker compose up --build
# → Frontend: http://localhost  |  Backend: http://localhost:8000

# Option B: Local development
cd backend && pip install -r requirements.txt && uvicorn app.main:app --port 8000 &
cd ../frontend && npm install && npm run dev
# → Frontend: http://localhost:5173  |  Backend: http://localhost:8000
```

Create a game. Move a piece. Stockfish hits back. **CHECKMATE.**

---

## 🔥 Highlights

- **Full chess engine** — every rule in the book: castling, en passant, promotion, fifty-move draw, threefold repetition
- **Stockfish 17 integration** — the strongest chess engine on Earth, running on your backend, depth 1–20
- **Real-time multiplayer** — WebSocket-powered PvP with instant state sync, reconnection support
- **Click-to-move UI** — valid move highlighting, last move markers, check indicators, smooth animations
- **Position evaluation** — live centipawn score so you always know who's winning
- **Hints on demand** — stuck? Ask Stockfish for the best move
- **Post-game analysis** — every move classified as excellent, good, inaccuracy, mistake, or blunder
- **Responsive dark UI** — Lichess-inspired theme, works on desktop and mobile
- **Zero cloud dependency** — everything runs on your machine, your data stays yours
- **Docker-ready** — one command to spin up frontend, backend, PostgreSQL, and Redis

---

## 🧠 How It Works (short)

```
┌──────────────────────────────────────────────────────────────┐
│                    BROWSER (React + Vite)                     │
│                                                              │
│   ChessBoard ──── Square ──── Piece                          │
│       │                                                      │
│   GameController ── MoveHistory ── GameStatus                │
│       │                                                      │
│   Zustand Store ◄──── chess.js (local validation)            │
│       │                                                      │
│       ├── REST ──────────────────────┐                       │
│       └── WebSocket ─────────────────┤                       │
└──────────────────────────────────────┤───────────────────────┘
                                       │
                                       ▼
┌──────────────────────────────────────────────────────────────┐
│                 SERVER (FastAPI + Python)                     │
│                                                              │
│   REST API ◄──► Game Manager ◄──► python-chess               │
│       │              │                                       │
│   WebSocket     Stockfish 17 (UCI subprocess)                │
│   Manager            │                                       │
│       │         ┌────┴────┐                                  │
│       │         │ analyse │ → eval, best move, hints         │
│       │         │ play    │ → AI opponent (depth 1-20)       │
│       │         │ review  │ → post-game blunder detection    │
│       │         └─────────┘                                  │
│       │                                                      │
│   SQLAlchemy ──► PostgreSQL (games, moves, players)          │
└──────────────────────────────────────────────────────────────┘
```

**Flow:** You click a square → chess.js validates locally → REST/WS sends to backend → python-chess confirms → if vs AI, Stockfish calculates → response broadcasts to all clients via WebSocket.

---

## 📦 Installation

### Prerequisites

| Tool | Version | Required |
|------|---------|----------|
| **Node.js** | 18+ | ✅ |
| **Python** | 3.10+ | ✅ |
| **Stockfish** | 17+ | ✅ (for AI) |
| **Docker** | 24+ | Optional |
| **PostgreSQL** | 16+ | Optional |
| **Redis** | 7+ | Optional |

### 🐳 Docker (Recommended)

Everything in one command. No setup headaches.

```bash
git clone git@github.com:aquilu/tutorial.git
cd tutorial
docker compose up --build
```

This spins up:
- **Frontend** on port `80` (Nginx + React build)
- **Backend** on port `8000` (FastAPI + Stockfish)
- **PostgreSQL** on port `5432` (game persistence)
- **Redis** on port `6379` (ready for session state)

### 🛠 From Source

```bash
# 1. Clone
git clone git@github.com:aquilu/tutorial.git
cd tutorial

# 2. Backend
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Configure
cp .env.example .env
# Edit .env → set STOCKFISH_PATH to your Stockfish binary

# 4. Start backend
uvicorn app.main:app --port 8000

# 5. Frontend (new terminal)
cd frontend
npm install
npm run dev
```

### 🐟 Installing Stockfish

```bash
# macOS
brew install stockfish

# Ubuntu/Debian
sudo apt install stockfish

# Windows (Chocolatey)
choco install stockfish

# Or download directly from https://stockfishchess.org/download/
```

---

## 🎮 Usage

### Start a Game vs AI

1. Open http://localhost:5173 (dev) or http://localhost (Docker)
2. Select **"vs AI"** mode
3. Adjust AI level (1 = beginner, 20 = grandmaster)
4. Click **"Start Game"**
5. Click a piece, then click a highlighted square to move
6. Stockfish responds instantly

### Start a Multiplayer Game

1. Player 1: Select **"Multiplayer"** → **"Start Game"**
2. Player 2: Joins via the game ID (API or shared link)
3. Both players see moves in real-time via WebSocket

### In-Game Actions

| Action | What it does |
|--------|-------------|
| **Click piece** | Shows valid moves as dots/rings |
| **Flip Board** | Rotate 180° |
| **Get Hint** | Stockfish suggests the best move |
| **Resign** | End the game immediately |
| **Analyze Game** | Post-game blunder/mistake/inaccuracy report |

---

## 🔌 API Reference

Base URL: `http://localhost:8000/api`

Interactive docs: `http://localhost:8000/docs` (Swagger UI)

### REST Endpoints

```
POST   /games                  Create a new game
GET    /games/{id}             Get game state
POST   /games/{id}/move        Make a move
POST   /games/{id}/join        Join a multiplayer game
POST   /games/{id}/resign      Resign
GET    /games/{id}/hint        Get Stockfish's best move suggestion
GET    /games/{id}/analyze     Full post-game analysis
GET    /games/waiting/list     List open multiplayer lobbies
GET    /health                 Health check
```

### WebSocket

```
WS /api/ws/{game_id}/{player_id}
```

**Messages received:**
```json
{ "type": "game_state", "data": { "fen": "...", "status": "active", ... } }
{ "type": "move", "data": { "san": "e4", "from": "e2", "to": "e4" } }
{ "type": "error", "data": { "message": "Illegal move" } }
{ "type": "player_disconnected", "data": { "player_id": "..." } }
```

**Messages sent:**
```json
{ "type": "move", "from": "e2", "to": "e4", "promotion": "q" }
```

### Example: Play a Full Turn via cURL

```bash
# Create game
GAME=$(curl -s -X POST http://localhost:8000/api/games \
  -H "Content-Type: application/json" \
  -d '{"mode":"vs_ai","player_name":"Magnus","ai_level":10}' \
  | python -c "import sys,json; print(json.load(sys.stdin)['id'])")

# Make a move — Stockfish responds automatically
curl -s -X POST "http://localhost:8000/api/games/$GAME/move" \
  -H "Content-Type: application/json" \
  -d '{"from_square":"e2","to_square":"e4"}'
```

---

## 🏗 Architecture

```
tutorial/
├── docker-compose.yml                 # Full-stack orchestration
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── main.py                    # FastAPI app, CORS, lifespan
│       ├── core/
│       │   ├── config.py              # Pydantic settings (.env)
│       │   └── database.py            # SQLAlchemy async (optional)
│       ├── models/
│       │   ├── game.py                # Game, Player, Move ORM models
│       │   └── schemas.py             # Request/response Pydantic schemas
│       ├── services/
│       │   ├── engine.py              # Stockfish UCI wrapper
│       │   └── game_manager.py        # In-memory game state machine
│       ├── api/
│       │   └── routes.py              # REST + WebSocket endpoints
│       └── websockets/
│           └── manager.py             # Connection rooms, broadcast
│
├── frontend/
│   ├── Dockerfile + nginx.conf
│   ├── package.json
│   ├── vite.config.js                 # Dev proxy → backend
│   └── src/
│       ├── main.jsx
│       ├── App.jsx                    # Layout shell
│       ├── store/
│       │   └── gameStore.js           # Zustand global state + WS
│       ├── components/
│       │   ├── ChessBoard.jsx         # 8×8 board with coordinates
│       │   ├── Square.jsx             # Visual states (selected, valid, check)
│       │   ├── Piece.jsx              # Unicode chess pieces
│       │   ├── GameController.jsx     # New game, hints, analysis UI
│       │   ├── GameStatus.jsx         # Turn, check, result display
│       │   └── MoveHistory.jsx        # PGN-style move list
│       └── styles/
│           └── index.css              # Dark theme, responsive
```

### Key Design Decisions

- **chess.js on frontend** — instant local validation, no round-trip for move legality
- **python-chess on backend** — authoritative game state, prevents tampering
- **Stockfish as subprocess** — UCI protocol, no WASM overhead, full engine power
- **In-memory game manager** — zero-config startup; PostgreSQL optional for persistence
- **Zustand over Redux** — minimal boilerplate, perfect for real-time state

---

## 🔒 Security Model

| Layer | Protection |
|-------|-----------|
| **Move validation** | Double-validated: chess.js (client) + python-chess (server). Server is authoritative. |
| **Game state** | Server-side only. Clients receive projections, never raw engine access. |
| **WebSocket** | Game-scoped rooms. Players only receive events for their own game. |
| **Stockfish** | Runs as isolated subprocess. No shell injection — moves are validated before passing to UCI. |
| **CORS** | Configurable origins via `CORS_ORIGINS` env var. |
| **Secrets** | `.env` excluded from git. Only `.env.example` is committed. |
| **Docker** | Backend runs as non-root. Stockfish sandboxed in container. |

> ⚠️ **Production checklist:** Add JWT authentication, rate limiting (`slowapi`), and HTTPS termination before exposing to the internet.

---

## 🧪 Testing

```bash
cd backend

# Unit tests — chess logic (castling, en passant, promotion, checkmate)
pytest tests/test_game_logic.py -v

# Integration tests — API endpoints (create, move, resign, 404s)
pytest tests/test_api.py -v

# All tests
pytest -v
```

Tests cover:
- ✅ Valid and invalid moves
- ✅ Pawn promotion
- ✅ Castling (kingside)
- ✅ En passant capture
- ✅ Checkmate detection (Scholar's mate)
- ✅ Stalemate detection
- ✅ PGN generation
- ✅ Game creation (AI + PvP)
- ✅ Multiplayer join flow
- ✅ API error handling (404, 400)
- ✅ Resign flow

---

## ⚙️ Configuration

All settings via environment variables (`.env` file):

```env
# Database (optional — app works without it)
DATABASE_URL=postgresql+asyncpg://chess:chess123@localhost:5432/chessdb

# Redis (optional — for future session/state persistence)
REDIS_URL=redis://localhost:6379/0

# Stockfish binary path
STOCKFISH_PATH=/usr/games/stockfish

# CORS allowed origins (comma-separated)
CORS_ORIGINS=http://localhost:5173,http://localhost

# Secret key for future auth features
SECRET_KEY=change-me-in-production
```

---

## 🗺 Roadmap

### Near Term
- [ ] JWT authentication and user accounts
- [ ] ELO rating system with leaderboard
- [ ] Game clock (bullet, blitz, rapid, classical)
- [ ] Drag & drop piece movement
- [ ] Opening book explorer

### Medium Term
- [ ] Tournament system (Swiss, round-robin)
- [ ] Spectator mode for live games
- [ ] Game import/export (PGN files)
- [ ] Puzzle trainer from real game positions
- [ ] Mobile-optimized PWA

### Long Term
- [ ] Multiple AI engines (Leela Chess Zero, Komodo)
- [ ] Distributed Stockfish analysis (multi-core)
- [ ] Social features (friends, chat, clubs)
- [ ] AI commentary powered by LLMs
- [ ] FIDE-compatible rating integration

---

## 🧰 Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 18, Vite 6, Zustand 5 | UI, bundling, state |
| **Chess (client)** | chess.js 1.0 | Local move validation |
| **Backend** | FastAPI, Uvicorn | REST API, WebSocket server |
| **Chess (server)** | python-chess 1.11 | Authoritative game logic |
| **AI Engine** | Stockfish 17 | Move calculation, analysis |
| **Database** | PostgreSQL 16 | Game persistence |
| **Cache** | Redis 7 | Session state (future) |
| **Containerization** | Docker, Docker Compose | Deployment |
| **Proxy** | Nginx | Frontend serving, API proxy |

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/elo-rating`)
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

Please follow existing code style — clean, modular, no over-engineering.

---

## 🙏 Special Thanks

- **[Stockfish](https://stockfishchess.org/)** — the open-source chess engine that makes this possible. Decades of community work in every evaluation.
- **[python-chess](https://python-chess.readthedocs.io/)** — elegant Python library that wraps the entire chess rulebook.
- **[chess.js](https://github.com/jhlywa/chess.js)** — the JavaScript chess logic that powers instant client-side validation.
- **[Lichess](https://lichess.org/)** — the gold standard of open-source chess platforms. Major UI inspiration.
- **[FastAPI](https://fastapi.tiangolo.com/)** — for making Python APIs actually enjoyable to build.
- Every open-source contributor who believes software should be free, fast, and yours.

---

<div align="center">

**Built with 🐍 Python, ⚛️ React, and ♟ Stockfish**

*Your move.*

</div>
