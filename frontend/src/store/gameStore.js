import { create } from 'zustand'
import { Chess } from 'chess.js'

const useGameStore = create((set, get) => ({
  // Game state
  gameId: null,
  chess: new Chess(),
  fen: 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',
  turn: 'w',
  status: null,
  mode: 'vs_ai',
  aiLevel: 10,
  moveHistory: [],
  legalMoves: [],
  evaluation: null,

  // UI state
  selectedSquare: null,
  validMoves: [],
  lastMove: null,
  isThinking: false,
  playerColor: 'w',
  flipped: false,

  // WebSocket
  ws: null,

  setGameId: (id) => set({ gameId: id }),

  newGame: async (mode = 'vs_ai', playerName = 'Player', aiLevel = 10) => {
    const chess = new Chess()
    set({
      chess,
      fen: chess.fen(),
      turn: 'w',
      status: 'active',
      mode,
      aiLevel,
      moveHistory: [],
      selectedSquare: null,
      validMoves: [],
      lastMove: null,
      evaluation: null,
      isThinking: false,
    })

    try {
      const res = await fetch('/api/games', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mode, player_name: playerName, ai_level: aiLevel }),
      })
      const data = await res.json()
      set({ gameId: data.id })
      get().connectWebSocket(data.id, playerName)
      return data
    } catch (e) {
      console.error('Failed to create game:', e)
    }
  },

  connectWebSocket: (gameId, playerId) => {
    const existingWs = get().ws
    if (existingWs) existingWs.close()

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const ws = new WebSocket(`${protocol}//${window.location.host}/api/ws/${gameId}/${playerId}`)

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data)

      if (msg.type === 'game_state') {
        const state = msg.data
        const chess = new Chess(state.fen)
        set({
          fen: state.fen,
          chess,
          turn: chess.turn(),
          status: state.status,
          moveHistory: state.move_history || [],
          legalMoves: state.legal_moves || [],
          evaluation: state.evaluation,
          isThinking: false,
        })
      } else if (msg.type === 'move') {
        const { chess } = get()
        const moveData = msg.data
        try {
          chess.move({ from: moveData.from, to: moveData.to, promotion: 'q' })
          set({
            fen: chess.fen(),
            turn: chess.turn(),
            lastMove: { from: moveData.from, to: moveData.to },
            moveHistory: [...get().moveHistory, moveData],
            evaluation: moveData.evaluation || get().evaluation,
            isThinking: false,
          })
        } catch {
          // Move might already be applied locally
        }
      }
    }

    ws.onclose = () => {
      console.log('WebSocket closed')
    }

    set({ ws })
  },

  selectSquare: (square) => {
    const { chess, selectedSquare, mode, turn, playerColor, isThinking } = get()

    if (isThinking) return
    if (mode === 'vs_ai' && turn !== playerColor) return

    // If a piece is already selected, try to move
    if (selectedSquare) {
      const moveResult = get().tryMove(selectedSquare, square)
      if (moveResult) return
    }

    // Select a new piece
    const piece = chess.get(square)
    if (piece && piece.color === turn) {
      const moves = chess.moves({ square, verbose: true })
      set({
        selectedSquare: square,
        validMoves: moves.map((m) => m.to),
      })
    } else {
      set({ selectedSquare: null, validMoves: [] })
    }
  },

  tryMove: (from, to) => {
    const { chess, mode, gameId } = get()

    // Check if promotion is needed
    const piece = chess.get(from)
    const isPromotion = piece?.type === 'p' &&
      ((piece.color === 'w' && to[1] === '8') || (piece.color === 'b' && to[1] === '1'))

    const promotion = isPromotion ? 'q' : undefined

    try {
      const move = chess.move({ from, to, promotion })
      if (!move) return false

      set({
        fen: chess.fen(),
        turn: chess.turn(),
        selectedSquare: null,
        validMoves: [],
        lastMove: { from, to },
        moveHistory: [...get().moveHistory, {
          san: move.san,
          uci: from + to + (promotion || ''),
          from,
          to,
        }],
      })

      // Send move to backend
      if (gameId) {
        if (mode === 'vs_ai') {
          set({ isThinking: true })
        }
        fetch(`/api/games/${gameId}/move`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ from_square: from, to_square: to, promotion }),
        }).then(res => res.json()).then(data => {
          if (data.ai_move) {
            const { chess } = get()
            try {
              chess.move({ from: data.ai_move.from, to: data.ai_move.to, promotion: 'q' })
              set({
                fen: chess.fen(),
                turn: chess.turn(),
                lastMove: { from: data.ai_move.from, to: data.ai_move.to },
                moveHistory: [...get().moveHistory, data.ai_move],
                evaluation: data.ai_move.evaluation,
                isThinking: false,
              })
            } catch {
              // AI move might come via WebSocket
              set({ isThinking: false })
            }
          } else {
            set({ isThinking: false })
          }

          if (data.game_state) {
            set({ status: data.game_state.status })
          }
        }).catch(() => set({ isThinking: false }))
      }

      return true
    } catch {
      set({ selectedSquare: null, validMoves: [] })
      return false
    }
  },

  getHint: async () => {
    const { gameId } = get()
    if (!gameId) return null
    try {
      const res = await fetch(`/api/games/${gameId}/hint`)
      return await res.json()
    } catch {
      return null
    }
  },

  analyzeGame: async () => {
    const { gameId } = get()
    if (!gameId) return null
    try {
      const res = await fetch(`/api/games/${gameId}/analyze`)
      return await res.json()
    } catch {
      return null
    }
  },

  resign: async () => {
    const { gameId } = get()
    if (!gameId) return
    await fetch(`/api/games/${gameId}/resign`, { method: 'POST' })
    set({ status: 'resigned' })
  },

  flipBoard: () => set((s) => ({ flipped: !s.flipped })),
}))

export default useGameStore
