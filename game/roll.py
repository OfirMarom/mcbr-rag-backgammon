from collections.abc import Sequence

class Roll:
            
    def __init__(self, roll=None, text=None):
        self.roll = None
        if roll is not None:
            self._from_roll(roll)  
        elif text is not None:
            self._from_text(text)
    
    def __str__(self):
        if self.is_single():
            return str(self.roll[0])
        else:
            return '{}-{}'.format(str(self.roll[0]),  str(self.roll[1]))
    
    def __iter__(self):
       dists = self._get_flattened_dists()
       return iter(dists)
   
    def __reversed__(self):
       dists = self._get_flattened_dists()
       return reversed(dists)
   
    def __eq__(self, roll):  
      if isinstance(roll, Roll):
          return self.roll == roll.roll
      elif isinstance(roll, Sequence):
          return self.roll == list(roll)    
      else:
           return False
            
    def get_iters(self):
        iters = [iter(self)]
        if not self.is_double():
            iters.append(reversed(self))
        return iters   
         
    def _from_roll(self, roll):
        if type(roll)==Roll:
            self.roll = roll.roll
        elif isinstance(roll, Sequence):
            if len(roll) == 1:
                self.roll = roll
            else:    
                val1 = roll[0]
                val2 = roll[1]
                self.roll = [None]*2
                self.roll[0] = max(val1, val2)
                self.roll[1] = min(val1, val2)
            self.roll = tuple(self.roll)    
            
    def _from_text(self, text):
        parts = text.split('-')
        val = int(parts[0])
        self.roll = [val]
        if len(parts)==2:
            val = int(parts[1])
            self.roll.append(val)
        self.roll = tuple(self.roll)    
            
        
    def is_single(self):
        return len(self.roll)==1
       
    def is_mixed(self):
        if self.is_single():
            return False
        return self.roll[0]!=self.roll[1]

    def is_double(self):
        if self.is_single():
            return False
        return self.roll[0]==self.roll[1]
    
    def _get_flattened_dists(self):
       dists = self._get_dists()
       return [k for k, v in dists.items() for _ in range(v)]  
   
    def _get_dists(self):
        dists = {}
        val0 = self.roll[0]    
        if self.is_single():
            dists[val0] = 1
        else:
            val1 = self.roll[1]
            if self.is_double():
                dists[val0] = 4
            else:
                dists[val0] = 1
                dists[val1] = 1 
        return dists    
    
    def _match_dist_to_roll_dists(self, roll_dists, dist):
        for _iter in [roll_dists, reversed(roll_dists)]:
            taken = []
            for val in _iter:
                for n in range(roll_dists[val]):
                    taken.append(val)
                    _sum = sum(taken)
                    if _sum == dist:
                        return taken
        return None        
                    
    def match_to_move(self, player, move):
        roll_dists = self._get_dists()      
        for move_step in move:
            move_dist = move_step.get_dist(player)
            taken = self._match_dist_to_roll_dists(roll_dists, move_dist)
            if taken is None:
                return False
            for roll_dist in taken:
                roll_dists[roll_dist] -= move_step.num 
                if roll_dists[roll_dist] < 0:
                    return False
        if sum(roll_dists.values()) != 0:
            return False
        return True
            
            
            
            
            