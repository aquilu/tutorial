import ChessBoard from './components/ChessBoard'
import MoveHistory from './components/MoveHistory'
import GameStatus from './components/GameStatus'
import GameController from './components/GameController'

export default function App() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>Chess Platform</h1>
      </header>

      <main className="app-main">
        <div className="game-panel left-panel">
          <GameController />
        </div>

        <div className="board-panel">
          <GameStatus />
          <ChessBoard />
        </div>

        <div className="game-panel right-panel">
          <MoveHistory />
        </div>
      </main>
    </div>
  )
}
