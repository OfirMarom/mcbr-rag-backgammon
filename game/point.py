import glb
from game.player import Player

class Point():
    
    def __init__(self, num, player):
        self.num = num
        self.player = Player(player)
 
    def __eq__(self, point):
        if not isinstance(point, Point):
            return False
        return self.player == point.player and self.num == point.num
    
    def get_num(self, apply_max=False):
        if apply_max:
            return min(self.num, glb.image_max_checkers)
        else:
            return self.num
        
    def is_occupied(self, player):
        return self.player == player
    
    def is_unoccupied(self):
        return self.player.is_none()
            
    def is_closed(self, player):
        return self.player == player and self.num > 1 
    
    def is_blot(self, player):
        return self.player == player and self.num == 1
    
    def is_landable(self, player):
        return self.is_occupied(player) or self.is_unoccupied() or self.is_blot(1-player)