const PIECE_SYMBOLS = {
  wk: '♔', wq: '♕', wr: '♖', wb: '♗', wn: '♘', wp: '♙',
  bk: '♚', bq: '♛', br: '♜', bb: '♝', bn: '♞', bp: '♟',
}

export default function Piece({ type, color }) {
  const key = color + type
  return (
    <span className={`piece piece-${color}`}>
      {PIECE_SYMBOLS[key] || ''}
    </span>
  )
}
