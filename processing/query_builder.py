from game.position import Position
from game.player import Player
from game.roll import Roll
from game.move import Move
import json

class QueryBuilder():
    
    def __init__(self):
        self.position = None
        self.player = None
        self.roll = None
        self.move = None
    
    
    def set_new_case(self, new_case):
        self.player = Player(new_case['player'])
        self.position = Position(gnubg_id= new_case['gnubg_id_before'])
        self.roll = Roll(text=new_case['roll'])
        self.move = Move(text=new_case['move'])
        
    def get_query(self):
        query = (
            'Consider the following Backgammon position:'
            '\n'
            '{}.'
            '\n'
            'Player {} rolls {} and moves {}.'
            '\n'
            'Can you provide an expert analysis of this move?'
            ).format(
                json.dumps(self.position.to_dict()),
                str(self.player),
                str(self.roll),
                str(self.move),
                ) 
        return query        
        