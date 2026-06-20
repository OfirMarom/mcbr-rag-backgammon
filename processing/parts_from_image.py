import random
import glb
import os
from utils import funcs
from PIL import Image
import math

class PartsFromImage():
    
    def __init__(self, img, landmarks, position=None, apply_random_padding=True):
        self.img = img
        self.landmarks = landmarks
        self.position = position
        self.point_width = round((landmarks['p6_right_x'] - landmarks['p1_left_x']) / 6)   
        self.bar_width = (landmarks['center_x'] - landmarks['p6_right_x'])*2        
        self.point_height = landmarks['p1_base_y'] - landmarks['p1_peak_y']
        self.point_gap = (landmarks['p1_peak_y'] - landmarks['center_y'])*2
        self.parts = {}
        self.data = {}
        self.apply_random_padding = apply_random_padding
    
    def convert(self):
        self._get_points()
        self._get_bar()
        
    def balance_empty(self):
        not_empty =  {key: value for key, value in self.data.items() if value['p0'] > 0 or value['p1'] > 0}
        empty = {key: value for key, value in self.data.items() if key not in not_empty}
        n_keep_empty =  math.ceil(len(not_empty)/glb.image_max_checkers)
        keep_keys = random.sample(list(empty), n_keep_empty)
        empty = {key: empty[key] for key in keep_keys}
        not_empty.update(empty)
        self.data = not_empty
        self.parts = {key: self.parts[key] for key in self.data }
        
        
    def save(self, base_filename):
        for k in self.parts:
            img_path = os.path.join(glb.parts_images_dir, base_filename + '_{}.png'.format(k))
            img = self.parts[k]
            img = img.resize((glb.image_part_width,glb.image_part_height))
            img.save(img_path)
            json_path = os.path.join(glb.parts_data_dir, base_filename + '_{}.json'.format(k))
            funcs.save_json(self.data[k], json_path)

                
    def _get_bar(self):
       
        img = self.img
        landmarks = self.landmarks
              
        left = landmarks['center_x'] - self.bar_width/2
        right = landmarks['center_x'] + self.bar_width/2
        lower = landmarks['center_y'] + self.point_gap + self.point_height
        upper = landmarks['center_y'] - self.point_gap - self.point_height
        
        pad_left = 1
        pad_upper = 2.5
        pad_right  = 1
        pad_lower = 2.5
        
        if self.apply_random_padding:
             pad_left = random.randint(0,2)
             pad_upper = random.randint(0,5)
             pad_right = random.randint(0,2)
             pad_lower = random.randint(0,5)
                         
        bar_img = img.crop((left-pad_left, upper-pad_upper, right+pad_right, lower+pad_lower))
        
        self.parts['bar'] = bar_img
               
        if self.position is not None:
            bar0 = self.position.get_bar(0)
            bar1 = self.position.get_bar(1)
            self.data['bar'] = { 'p0': bar0.get_num(), 'p1': bar1.get_num() }
        
    def _get_points(self):
        
        img = self.img
        landmarks = self.landmarks
        
        left = self.landmarks['p1_left_x']
        lower = self.landmarks['p1_base_y']
        upper = self.landmarks['p1_peak_y']

        point_index = 1
        index_dir = 1
        
        for i in range(1,25):
            
            right = left + self.point_width
            
            pad_left = 1
            pad_upper = 5
            pad_right  = 1
            pad_lower = 5
            
            if self.apply_random_padding:
                 pad_left = random.randint(0,2)
                 pad_upper = random.randint(0,10)
                 pad_right = random.randint(0,2)
                 pad_lower = random.randint(0,10)
                 
            point_img = img.crop((left-pad_left, upper-pad_upper, right+pad_right, lower+pad_lower))
            
            self.parts[str(point_index)] = point_img
            
            if self.position is not None:
                point = self.position.get_point(point_index)
                num0 = 0
                num1 = 0
                if point.player==0:
                    num0 = point.get_num(apply_max=True)
                elif point.player==1:
                    num1 = point.get_num(apply_max=True)
                self.data[str(point_index)] = { 'p0': num0, 'p1': num1 }
  
            left = right
            
            point_index += index_dir
            
            if i == 6 or i == 18:
                left = landmarks['p6_right_x']  + self.bar_width
               
            if i == 12:
                img = img.rotate(180).transpose(Image.FLIP_LEFT_RIGHT)    
                lower = (img.height - landmarks['p1_base_y']) + 2*self.point_height + self.point_gap
                upper = lower - self.point_height
                left = landmarks['p1_left_x']
                point_index = 24
                index_dir = -1