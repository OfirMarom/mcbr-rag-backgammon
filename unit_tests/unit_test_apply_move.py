from game.position import Position
from game.move import Move
from game.move_step import MoveStep

position = Position(gnubg_id='4HPhARLgc/BBEA')    
position.print()

move_steps = MoveStep.list_from_text('6/4*/2*(2)')

move = Move(move_steps=move_steps)
move.apply(1, position)

position.print()