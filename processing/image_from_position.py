import glb
import os
from PIL import Image
import random

class ImageFromPosition():
    
    def __init__(self, position):
        self.position = position
        self.metadata_key = random.choice(list(glb.board_to_image_metadata.keys()))
        self.metadata = glb.board_to_image_metadata[self.metadata_key]
        self.asset_dir = os.path.join(glb.assets_board_dir, self.metadata_key)
        self.img = Image.open(os.path.join(self.asset_dir, 'board.png'))
        self.checker_imgs = {
            0 : Image.open(os.path.join(self.asset_dir, 'checker0.png')),
            1 : Image.open(os.path.join(self.asset_dir, 'checker1.png'))
            }
        self.mode = 'random'
     
    def save(self):
        gnubg_id = self.position.to_gnubg_id(base=16)
        img = self.img
        img = img.resize((glb.image_dim, glb.image_dim))
        img = img.convert('L')
        filename = '{}-{}.png'.format(gnubg_id, self.metadata_key)
        path = os.path.join(glb.board_images_dir, filename)
        img.save(path)
        self.img = img
        self.img.close()
                          
           
    def convert(self):
        self._set_points()
        self._set_bar()
        
    def _get_random(self, _range):
        if self.mode == 'random':
            return random.randint(-_range, _range)
        elif self.mode == 'left':
            return -_range
        elif self.mode == 'right':
            return _range
        elif self.mode == 'center':
            return 0
        else:
            raise Exception('mode not valid')
        
        
    def _set_bar(self):
           range_x = self.metadata['range_x']
           range_y = self.metadata['range_x']
           bar_range_start_y = self.metadata['bar_range_start_y']
           start_x = self.metadata['bar_start_x'] + self._get_random(range_x)
           start_y = self.metadata['bar_start_y'] + self._get_random(bar_range_start_y)
           inc_y = self.metadata['inc_y'] + self._get_random(range_y)
           x = start_x
           players = [0, 1]
           random.shuffle(players)
           first = True
           for i, player in enumerate(players):  
               bar = self.position.get_bar(player)
               checker = self._get_checker(bar.player)
               num_checkers = bar.get_num(apply_max=True)
               _dir = 1 if i == 0 else -1
               y = start_y 
               for j in range(0, num_checkers):
                   if not first:
                       y = y + _dir*inc_y
                   coord = (x, y)
                   self._paste_checker(coord, checker)
                   first=False
               
    def _set_points(self):   
        range_x = self.metadata['range_x']
        range_y = self.metadata['range_x']  
        start_x = self.metadata['start_x'] + self._get_random(range_x)
        start_y = self.metadata['start_y'] + self._get_random(range_y)
        inc_x = self.metadata['inc_x']
        inc_y = self.metadata['inc_y'] + self._get_random(range_y)
        bar_width = self.metadata['bar_width']
        x = start_x
        for i in range(1,25):
            point = self.position.get_point(i)
            checker = self._get_checker(point.player)
            y = start_y
            num_checkers = point.get_num(apply_max=True)
            for j in range(0, num_checkers):
                coord = (x, y)
                self._paste_checker(coord, checker)
                y -= inc_y
            if i == 6 or i == 18:
                x += bar_width
            x += inc_x
            y = start_y
            if i == 12:
                self.img = self.img.rotate(180)
                x = start_x
                y = start_y 
        self.img = self.img.rotate(180)

     
    def _get_checker(self, player):
        if player.is_none():
            return None
        return self.checker_imgs[player.player]
        
    def _paste_checker(self, coord, checker):
        checker_mask = checker.convert('L').point(lambda x: x > 0 and 255)
        coord = (coord[0] - checker.width // 2, coord[1] - checker.height//2)
        self.img.paste(checker, coord, checker_mask)
        