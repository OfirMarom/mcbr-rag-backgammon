import glb
from utils import funcs
from game.point import Point
from game.player import Player
import base64
import functools
import random

class Position():
    
    def generate_random_position():
        position = Position()
        left_point_indexes = list(range(0,26))
        left_checkers = { 0: random.randrange(0, glb.num_checkers_per_player), 
                         1: random.randrange(0, glb.num_checkers_per_player)}
        while (left_checkers[0] > 0 or left_checkers[1] > 0) and len(left_point_indexes)>0:
            point_index = random.choice(left_point_indexes)
            if point_index==0:
                player = 0
            elif point_index==25:
                player = 1
            else:    
                player = random.randint(0, 1)    
            if left_checkers[player] == 0:
                 continue 
            num = random.randint(1, min(glb.image_max_checkers, left_checkers[player]))
            point = Point(num, player)
            position.set_point(point_index, point)
            left_checkers[player] -= num
            left_point_indexes.remove(point_index)
        return position
            
    
    def swap_players_decorator(method):
        @functools.wraps(method)
        def wrapper(self, *args, **kwargs):
            player = args[0]
            if isinstance(self, Position):
                position = self
            elif hasattr(self, 'position'):    
                position = self.position
            else:
                raise Exception('decorator can only be applied to position objects or objects that have "position" field')
            swap=False
            if player==1:
                swap=True
            if swap:
                position.swap_players()
                position.is_swapped=True
                player = Player(0)
            args = (player,) + args[1:]
            result = method(self, *args, **kwargs)
            if swap:
                position.swap_players()
                position.is_swapped=False
            return result
        return wrapper
     
    def __init__(self, gnubg_id=None, parts=None):
        self.points = None
        self.off0 = None
        self.off1 = None
        self.is_swapped=False
        self._init_points()
        if gnubg_id is not None:
            self._from_gnubg_id(gnubg_id)
        elif parts is not None:
            self._from_parts(parts)
            
    def __str__(self):
        return self._to_str()
            
    def __eq__(self, position):
        if not isinstance(position, Position):
           return False
        for i in range(0,len(self.points)):
            point1 = self.get_point(i)
            point2 = position.get_point(i)
            if point1 != point2:
                return False
        if self.off0 != position.off0:
             return False
        if self.off1 != position.off1:
             return False
        return True
   
    def _init_points(self):
        n_points = 26
        self.points = [None] * n_points
        self.points[0] = Point(0, 0)
        for i in range(1,n_points-1):
            self.points[i] = Point(0, None)  
        self.points[n_points-1] = Point(0, 1) 
        self.off0 = 0
        self.off1 = 0
    
    def swap_players(self):
        n_points = len(self.points)
        points = [None] * n_points
        def swap_point(from_index, to_index):
            point = self.points[from_index]
            point.player.swap()
            points[to_index] = point
        for i in range(0, n_points):
            swap_point(i, n_points-(i+1))
        off0 = self.off0    
        off1 = self.off1
        self.off0 = off1
        self.off1 = off0
        self.points = points
        
    def _from_gnubg_id(self, gnubg_id):
        if len(gnubg_id)==14:
            key = base64.b64decode(gnubg_id + '==')
        elif len(gnubg_id)==20:    
            key = funcs.gnubg_base16_to_bytes(gnubg_id)
        else:
            raise Exception('gnubg id is invalid')

        bit_index = 0
        total0 = 0
        total1 = 0     
        
        for i in reversed(range(1, 25)):
            point = self.get_point(i)
            while (key[bit_index // 8] >> (bit_index % 8)) & 1 == 1:
                point.num+=1
                if point.player.is_none():
                    point.player = Player(0)
                total0 += 1
                bit_index += 1
            bit_index += 1
            
        bar0 = self.get_bar(0)
        while (key[bit_index // 8] >> (bit_index % 8)) & 1 == 1:
            bar0.num += 1
            total0 +=1
            bit_index += 1
        bit_index += 1 
        
        for i in range(1, 25):
            point = self.get_point(i)
            while (key[bit_index // 8] >> (bit_index % 8)) & 1 == 1:
                point.num+=1
                if point.player.is_none():
                    point.player = Player(1)
                total1 += 1
                bit_index += 1
            bit_index += 1
     
        bar1 = self.get_bar(1)       
        while (key[bit_index // 8] >> (bit_index % 8)) & 1 == 1:
            bar1.num += 1
            total1 += 1
            bit_index += 1            
        
        self.off0 = glb.num_checkers_per_player - total0
        self.off1 = glb.num_checkers_per_player - total1
    
    def _from_parts(self, parts):
        total0 = 0
        total1 = 0
        for i in range(1,25):
            point_data = parts[str(i)] 
            num_p0 = point_data['p0']
            num_p1 = point_data['p1']
                                  
            if num_p0 == 0 and num_p1 == 0:
                num = 0
                player = None
            elif num_p0 > 0 and num_p1 == 0:
                num = num_p0
                total0 += num
                player = 0
            elif num_p0 == 0 and num_p1 > 0:
                num = num_p1
                total1+=num
                player = 1
            else:
                print('point has both players checkers {}'.format(str(i)))
                return
            self.set_point(i, Point(num, player))    
        bar = parts['bar']
        num_p0 = bar['p0']
        num_p1 = bar['p1']
        self.set_point(0, Point(num_p0, 0))
        self.set_point(25, Point(num_p1, 1))
        total0 += num_p0
        total1 += num_p1
        self.off0 = glb.num_checkers_per_player - total0
        self.off1 = glb.num_checkers_per_player - total1
        
    def get_point(self, index):
        return self.points[index]
       
    def set_point(self, index, point):
        self.points[index] = point    

    def get_bar(self, player):
        return self.points[0] if player == 0 else self.points[25]
    
    def get_off(self, player):
        return self.off0 if player == 0 else self.off1
    
    def count_closed(self, player, indexes):
        count = 0
        for i in indexes:
            point = self.get_point(i)
            if point.is_closed(player):
                count+=1
        return count

    def count_blots(self, player, indexes):
        count = 0
        for i in indexes:
            point = self.get_point(i)
            if point.is_blot(player):
                count+= 1
        return count
            
    def count_checkers(self, player, indexes):
        count = 0
        for i in indexes:
            point = self.get_point(i)
            if point.is_occupied(player):
                count+= point.num
        return count
 
    def is_valid(self):
        counts = {0:0, 1:0}
        for i in range(1,25):
            point = self.get_point(i)
            if point.num < 0:
                return False
            if point.player == 0:
               counts[0] += point.num
            if point.player == 1:
                counts[1] += point.num
        for player in [0,1]:
            bar = self.get_bar(player)
            if bar.num < 0:
                return False
            counts[player]+=bar.num
            off = self.get_off(player)
            if off < 0:
                return False
            counts[player] += off
        if counts[0] != glb.num_checkers_per_player or counts[1] != glb.num_checkers_per_player:
            return False
        return True
    
    def get_diffs(self, position):
        diffs = {}
        for i in range(1,25):
            point_old = self.get_point(i)
            point_new = position.get_point(i)
            if point_old != point_new:
                if point_new.is_unoccupied():
                    diffs[i] = {}
                else:    
                    diffs[i] = { str(point_new.player): point_new.num }
        
        for player in [0,1]:       
            bar_old = self.get_bar(player)
            bar_new = position.get_bar(player)
            if bar_old != bar_new:
                if 'bar' not in diffs:
                    diffs['bar']  = {}
                diffs['bar'][glb.player_symbols[player][0]] = bar_new.num
            
        for player in [0,1]:       
            off_old = self.get_off(player)
            off_new = position.get_off(player)
            if off_old != off_new:
                if 'off' not in diffs:
                    diffs['off']  = {}
                diffs['off'][glb.player_symbols[player][0]] = off_new
                
        return diffs        
    
    @swap_players_decorator
    def is_bearoff(self, player):
        outer_indexes = [0] + glb.board_quadrants[1] + glb.board_quadrants[2] + glb.board_quadrants[3]
        total = self.count_checkers(player, outer_indexes) 
        if total == 0:
            return True
        else:
            return False
        
    def to_gnubg_id(self, base=64):
        key = bytearray(10)
        bit_index = 0
        
        for i in range(24, 0, -1):
            point = self.get_point(i)
            num = 0
            if point.is_occupied(0):
                num = point.num
            for _ in range(num):
                key[bit_index // 8] |= 1 << (bit_index % 8)
                bit_index += 1
            bit_index += 1
            
        bar0 = self.get_bar(0) 
        for _ in range(bar0.num):
            key[bit_index // 8] |= 1 << (bit_index % 8)
            bit_index += 1
        bit_index += 1
        
        for i in range(1, 25):
            point = self.get_point(i)
            num = 0
            if point.is_occupied(1):
                num = point.num
            for _ in range(num):
                key[bit_index // 8] |= 1 << (bit_index % 8)
                bit_index += 1
            bit_index += 1
            
        bar1 = self.get_bar(1) 
        for _ in range(bar1.num):
            key[bit_index // 8] |= 1 << (bit_index % 8)
            bit_index += 1
            
        if base==64:    
            gnubg_id = base64.b64encode(key).decode('utf-8')
            gnubg_id = gnubg_id.rstrip('=')
        elif base==16:
            gnubg_id = key.hex()
            gnubg_id = ''.join(glb.base16_char_to_gnubg[char] for char in gnubg_id)
        else:
            raise Exception('base not supported')
            
        return gnubg_id
    
    def to_dict(self):
        d = {}
        for i in range(1, 25):
            point = self.get_point(i)
            if not point.player.is_none():
                player_symbol =  str(point.player)
                d[i] = { player_symbol: point.num } 
        bar0 = self.get_bar(0)
        bar1 = self.get_bar(1)
        if bar0.num > 0 or bar1.num > 0:
            d['bar'] = {}
            if bar0.num > 0:
                d['bar'][glb.player_symbols[0][0]] = bar0.num
            if bar1.num > 0:
                d['bar'][glb.player_symbols[1][0]] = bar1.num
        return d       
              
    def _to_str(self):
        s = ''
        for j in range(0,7):
            for i in range(1,13):
                index = 25-i
                point_num = str(index)
                if j == 0:
                    fill = '' if len(point_num)==2 else '0'
                    s+= fill + '{}'.format(point_num)  + ' '
                else:    
                    point = self.get_point(index)
                    player = point.player
                    num = point.num
                    symbol = '-'
                    if player==0 and num>=j:
                        symbol = str(player)
                    elif player==1 and num>=j:
                        symbol = str(player)
                    space = ' ' if len(point_num)==2 else ''    
                    s += symbol + space + ' '
            s+= '\n'  
        for j in range(5,-1,-1):
            for i in range(1,13):
                index = i
                point_num = str(i)
                if j == 0:
                    fill = '' if len(point_num)==2 else '0'
                    s+=  fill + '{}'.format(point_num)  + ' '
                else:    
                    point = self.get_point(index)
                    player = point.player
                    num = point.num
                    symbol = '-'
                    if player==0 and num>=j:
                        symbol= str(player)
                    elif player==1 and num>=j:
                        symbol= str(player)
                    space = ' '
                    s+= symbol + space+ ' '
            s+='\n'
        bar0 = self.get_bar(0)
        s += 'w bar: {}'.format(str(bar0.num)) + ' '
        bar1 = self.get_bar(1)
        s += 'b bar: {}'.format(str(bar1.num)) + '\n'
        s += 'w off: {}'.format(str(self.off0)) + ' '
        s += 'b off: {}'.format(str(self.off1))
        return s     

    def print(self):
        print(self._to_str())
