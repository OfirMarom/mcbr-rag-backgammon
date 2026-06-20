import re
from game.player import Player

class MoveStep():
    
    def list_from_text(text):
        move_steps = [] 
        parts = text.split('/')
        n_parts = len(parts)
        num_checkers = None
        for i in range(n_parts-1):
       
            move_step = MoveStep(None, None, None, None)
            start = parts[i]
            end = parts[i+1]
            
            if start.endswith('*'):
                start = start[0:-1] 
                   
            if start.isdigit():
                move_step.start = int(start)
            else:
                move_step.start = start
            
            if i == n_parts-2:   
                mult_checkers = re.search(r'\([2-4]\)$', end)
                if mult_checkers:
                    s = mult_checkers.start()
                    e = mult_checkers.end()
                    num_checkers = int(end[s:e][1])
                    end = end[:s]
                else:
                    num_checkers=1   
                    
            if end.endswith('*'): 
                end = end[0:-1] 
                move_step.is_hit = True
            else:
                move_step.is_hit = False
                            
            if end.isdigit():
                move_step.end = int(end)
            else:
                move_step.end = end 
            
            move_steps.append(move_step)
        
        for move_step in move_steps:
            move_step.num = num_checkers
            
        return move_steps
    
    def __init__(self, start, end, num, is_hit):
        self.start = start
        self.end = end
        self.num = num
        self.is_hit = is_hit
       
    def __str__(self):
        text = str(self.start) + '/' + str(self.end)
        if self.is_hit:
            text+= '*'    
        if self.num > 1:
            text += '(' + str(self.num) + ')'
        return text 
    
    def __hash__(self):
        return hash((self.start, self.end, self.num, self.is_hit))
        
    def __eq__(self, other):
        if not isinstance(other, MoveStep):
            return False
        return self.__dict__ == other.__dict__
        
    def start_is_bar(self):
        return True if isinstance(self.start, str) else False
    
    def end_is_off(self):
        return True if isinstance(self.end, str) else False
    
    def get_dist(self, player):
        start = self.start
        end = self.end
        if self.start_is_bar():
            if player == 0:
                start = 0
            else:
                start = 25
        if self.end_is_off():
            if player==0:
                end=25
            else:
                end=0
        return abs(start-end)
    
    def _get_start_point(self, player, position):
        if isinstance(self.start, str):
            if player == 0:
                return position.get_bar(0)
            else:
                return position.get_bar(1)
        else:
            return position.get_point(self.start)
        
    def _get_end_point(self, player, position):
        if isinstance(self.end, str):
            return None
        else:
            return position.get_point(self.end)
                   
    def apply(self, player, position):
           
           start_point = self._get_start_point(player, position)
           
           if not start_point.is_occupied(player) or start_point.num < self.num:
               return False
        
           end_point = self._get_end_point(player, position)
           
           if end_point is not None:
           
               if not end_point.is_landable(player):
                   return False
               
               if self.is_hit and not end_point.is_blot(1-player):
                   return False
               
               if self.is_hit==False and end_point.is_blot(1-player):
                   return False
           else:
               
               if self.is_hit:
                   return False
               
               if not position.is_bearoff(player):
                   return False
           
               
           start_point.num -= self.num
           if start_point.num == 0:
               start_point.player = Player()
                  
           if self.is_hit or (self.is_hit is None and end_point.is_blot(1-player)):
               self.is_hit = True
               bar_opp = position.get_bar(1-player)
               bar_opp.num += 1
               end_point.num -= 1
           
           if end_point is not None:    
               end_point.num += self.num
               end_point.player = Player(player)
           
           return True    


    def unapply(self, player, position):
       
        bar_opp = position.get_bar(1-player)
       
        if self.is_hit and bar_opp.num==0:
            return False
       
        start_point = self._get_start_point(player, position)
     
        if not start_point.is_landable(player):
            return False
           
        end_point = self._get_end_point(player, position)
     
        if end_point is not None:
            
            if not end_point.is_occupied(player) or end_point.num < self.num:
                return False
         
            if self.is_hit and end_point.num > self.num:
                return False
        else:
            
            if self.is_hit:
                return False
            
            if not position.is_bearoff(player):
                return False
       
        start_point.num += self.num
        start_point.player = Player(player)
       
        if end_point is not None:
            end_point.num -= self.num 
            if end_point.num == 0:
                end_point.player = Player()
         
        if self.is_hit:
            end_point.num = 1
            end_point.player = Player(1-player)
            bar_opp.num -= 1
            
        return True
            