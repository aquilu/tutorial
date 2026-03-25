import Piece from './Piece'

export default function Square({
  square,
  piece,
  isLight,
  isSelected,
  isValidMove,
  isLastMoveFrom,
  isLastMoveTo,
  isCheck,
  onClick,
}) {
  let className = `square ${isLight ? 'light' : 'dark'}`
  if (isSelected) className += ' selected'
  if (isValidMove) className += ' valid-move'
  if (isLastMoveFrom || isLastMoveTo) className += ' last-move'
  if (isCheck) className += ' in-check'

  return (
    <div className={className} onClick={() => onClick(square)}>
      {isValidMove && !piece && <div className="move-dot" />}
      {isValidMove && piece && <div className="capture-ring" />}
      {piece && <Piece type={piece.type} color={piece.color} />}
    </div>
  )
}
