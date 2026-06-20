import glb

class Player:
  
    def __init__(self, player=None):
        self.player = None
        if player is not None:
            self._from_player(player)
            
    def __eq__(self, player):
       if isinstance(player, int):
           return self.player==player
       elif isinstance(player, Player):
           return self.player==player.player
       else:
            return False 
        
    def __rsub__(self, other):
        if self.player is None:
            return None
        if isinstance(other, int) and other == 1:
            return 1 - self.player
        else:
            return NotImplemented
        
    def __str__(self):
        return glb.player_symbols[self.player][0]
      
    def is_none(self):
        return self.player is None
    
    def _from_player(self, player):
        if type(player)==Player:
            self.player = player.player
        elif type(player)==int:
            self.player=player
            
    def swap(self):
        if not self.is_none():
            self.player = 1 - self.player