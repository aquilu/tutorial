import { useMemo } from 'react'
import Square from './Square'
import useGameStore from '../store/gameStore'

const FILES = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
const RANKS = ['8', '7', '6', '5', '4', '3', '2', '1']

export default function ChessBoard() {
  const {
    chess, selectedSquare, validMoves, lastMove, flipped, selectSquare, turn,
  } = useGameStore()

  const board = useMemo(() => chess.board(), [chess, chess.fen()])

  const ranks = flipped ? [...RANKS].reverse() : RANKS
  const files = flipped ? [...FILES].reverse() : FILES

  // Find king in check
  let kingInCheck = null
  if (chess.isCheck()) {
    for (let r = 0; r < 8; r++) {
      for (let f = 0; f < 8; f++) {
        const p = board[r][f]
        if (p && p.type === 'k' && p.color === turn) {
          kingInCheck = FILES[f] + RANKS[r]
        }
      }
    }
  }

  return (
    <div className="chess-board">
      {ranks.map((rank, ri) => (
        <div key={rank} className="board-row">
          <div className="rank-label">{rank}</div>
          {files.map((file, fi) => {
            const square = file + rank
            const boardRank = RANKS.indexOf(rank)
            const boardFile = FILES.indexOf(file)
            const piece = board[boardRank]?.[boardFile]
            const isLight = (boardRank + boardFile) % 2 === 0

            return (
              <Square
                key={square}
                square={square}
                piece={piece}
                isLight={isLight}
                isSelected={selectedSquare === square}
                isValidMove={validMoves.includes(square)}
                isLastMoveFrom={lastMove?.from === square}
                isLastMoveTo={lastMove?.to === square}
                isCheck={kingInCheck === square}
                onClick={selectSquare}
              />
            )
          })}
        </div>
      ))}
      <div className="file-labels">
        <div className="rank-label" />
        {files.map((f) => (
          <div key={f} className="file-label">{f}</div>
        ))}
      </div>
    </div>
  )
}
