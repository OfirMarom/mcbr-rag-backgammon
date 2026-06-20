from game.move_step import MoveStep

class Move:

    def __init__(self, move_steps=None, text=None):
        self.move_steps = None
        if move_steps is not None:
            self._from_move_steps(move_steps)
        elif text is not None:
            self._from_text(text)
    
    def __str__(self):
        text = ''
        for move_step in self.move_steps:
            text += str(move_step) + ' '
        text = text.strip()
        return text
   
    def __hash__(self):
        return hash(self.move_steps)

    def __iter__(self):
       return iter(self.move_steps)
   
    def __eq__(self, other):
        if not isinstance(other, Move):
            return False
        if len(self.move_steps) != len(other.move_steps):
            return False
        for x, y in zip(self.move_steps, other.move_steps):
            if x != y:
                return False
        return True   
    
    def __lt__(self, other):
        if not isinstance(other, Move):
            return NotImplemented
        return str(self) < str(other)

    
    def _from_move_steps(self, move_steps):
        self.move_steps = tuple(move_steps)
        
    def _from_text(self, text):
        self.move_steps = []
        parts = text.split(' ')
        for part in parts:
            move_steps = MoveStep.list_from_text(part)
            self.move_steps += move_steps
        self.move_steps = tuple(self.move_steps)    
                
    def apply(self, player, position, forward=True, reverse_move=True):
         move_steps_applied = []
         _iter = self.move_steps if forward else reversed(self.move_steps)
         success = False
         for move_step in _iter:
             success = move_step.apply(player, position) if forward else move_step.unapply(player, position)
             if not success:
                 break
             move_steps_applied.append(move_step)
         if reverse_move:    
             for move_step in reversed(move_steps_applied):
                 move_step.unapply(player, position) if forward else move_step.apply(player, position)
         return success        