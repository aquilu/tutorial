import useGameStore from '../store/gameStore'

export default function MoveHistory() {
  const { moveHistory } = useGameStore()

  const pairs = []
  for (let i = 0; i < moveHistory.length; i += 2) {
    pairs.push({
      number: Math.floor(i / 2) + 1,
      white: moveHistory[i],
      black: moveHistory[i + 1] || null,
    })
  }

  return (
    <div className="move-history">
      <h3>Moves</h3>
      <div className="moves-list">
        {pairs.map((pair) => (
          <div key={pair.number} className="move-pair">
            <span className="move-number">{pair.number}.</span>
            <span className="move white-move">{pair.white?.san || ''}</span>
            <span className="move black-move">{pair.black?.san || ''}</span>
          </div>
        ))}
        {moveHistory.length === 0 && (
          <p className="no-moves">No moves yet</p>
        )}
      </div>
    </div>
  )
}
