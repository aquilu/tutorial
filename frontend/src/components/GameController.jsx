import { useState } from 'react'
import useGameStore from '../store/gameStore'

export default function GameController() {
  const { newGame, resign, flipBoard, getHint, analyzeGame, status, gameId } = useGameStore()
  const [aiLevel, setAiLevel] = useState(10)
  const [mode, setMode] = useState('vs_ai')
  const [hint, setHint] = useState(null)
  const [analysis, setAnalysis] = useState(null)
  const [showAnalysis, setShowAnalysis] = useState(false)

  const isGameOver = ['checkmate', 'stalemate', 'draw', 'resigned'].includes(status)

  const handleNewGame = () => {
    setHint(null)
    setAnalysis(null)
    setShowAnalysis(false)
    newGame(mode, 'Player', aiLevel)
  }

  const handleHint = async () => {
    const result = await getHint()
    if (result) setHint(result)
  }

  const handleAnalyze = async () => {
    const result = await analyzeGame()
    if (result) {
      setAnalysis(result)
      setShowAnalysis(true)
    }
  }

  return (
    <div className="game-controller">
      <div className="control-group">
        <h3>New Game</h3>
        <div className="control-row">
          <label>Mode:</label>
          <select value={mode} onChange={(e) => setMode(e.target.value)}>
            <option value="vs_ai">vs AI</option>
            <option value="pvp">Multiplayer</option>
          </select>
        </div>

        {mode === 'vs_ai' && (
          <div className="control-row">
            <label>AI Level: {aiLevel}</label>
            <input
              type="range"
              min="1"
              max="20"
              value={aiLevel}
              onChange={(e) => setAiLevel(Number(e.target.value))}
            />
          </div>
        )}

        <button className="btn btn-primary" onClick={handleNewGame}>
          Start Game
        </button>
      </div>

      {gameId && (
        <div className="control-group">
          <h3>Actions</h3>
          <div className="btn-group">
            <button className="btn" onClick={flipBoard}>
              Flip Board
            </button>

            {!isGameOver && (
              <>
                <button className="btn" onClick={handleHint}>
                  Get Hint
                </button>
                <button className="btn btn-danger" onClick={resign}>
                  Resign
                </button>
              </>
            )}

            {isGameOver && (
              <button className="btn btn-secondary" onClick={handleAnalyze}>
                Analyze Game
              </button>
            )}
          </div>
        </div>
      )}

      {hint && (
        <div className="hint-box">
          <h4>Hint</h4>
          <p>Best move: <strong>{hint.best_move}</strong></p>
          <p>Eval: {hint.evaluation > 0 ? '+' : ''}{hint.evaluation.toFixed(1)}</p>
          {hint.mate_in && <p>Mate in {hint.mate_in}!</p>}
        </div>
      )}

      {showAnalysis && analysis && (
        <div className="analysis-panel">
          <h4>Game Analysis</h4>
          <div className="analysis-summary">
            <span className="blunder">Blunders: {analysis.summary.blunders}</span>
            <span className="mistake">Mistakes: {analysis.summary.mistakes}</span>
            <span className="inaccuracy">Inaccuracies: {analysis.summary.inaccuracies}</span>
          </div>
          <div className="analysis-moves">
            {analysis.moves.map((m, i) => (
              <div key={i} className={`analysis-move ${m.classification}`}>
                <span>{m.move_number}. {m.san}</span>
                <span className="eval">{m.evaluation > 0 ? '+' : ''}{m.evaluation.toFixed(1)}</span>
                {m.classification !== 'good' && m.classification !== 'excellent' && (
                  <span className={`badge ${m.classification}`}>{m.classification}</span>
                )}
                {m.classification === 'excellent' && (
                  <span className="badge excellent">!</span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
