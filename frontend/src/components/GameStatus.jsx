import useGameStore from '../store/gameStore'

const STATUS_MESSAGES = {
  checkmate: 'Checkmate!',
  stalemate: 'Stalemate - Draw',
  draw: 'Draw',
  resigned: 'Resigned',
  waiting: 'Waiting for opponent...',
}

export default function GameStatus() {
  const { chess, turn, status, isThinking, evaluation, mode } = useGameStore()

  const isCheck = chess.isCheck()
  const isGameOver = ['checkmate', 'stalemate', 'draw', 'resigned'].includes(status)

  const turnLabel = turn === 'w' ? 'White' : 'Black'

  return (
    <div className={`game-status ${isGameOver ? 'game-over' : ''}`}>
      {isGameOver ? (
        <div className="status-message">
          <span className="status-icon">
            {status === 'checkmate' ? (turn === 'w' ? '⬛ Black wins' : '⬜ White wins') : ''}
          </span>
          <span className="status-text">{STATUS_MESSAGES[status]}</span>
        </div>
      ) : (
        <div className="status-message">
          <span className={`turn-indicator ${turn}`} />
          <span className="status-text">
            {isThinking ? 'AI thinking...' : `${turnLabel} to move`}
            {isCheck && ' - Check!'}
          </span>
        </div>
      )}

      {evaluation !== null && mode === 'vs_ai' && (
        <div className="evaluation-bar">
          <span className="eval-label">Eval:</span>
          <span className={`eval-value ${evaluation > 0 ? 'white-advantage' : 'black-advantage'}`}>
            {evaluation > 0 ? '+' : ''}{evaluation.toFixed(1)}
          </span>
        </div>
      )}
    </div>
  )
}
