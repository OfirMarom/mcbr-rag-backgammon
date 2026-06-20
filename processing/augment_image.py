import glb
import os
import random
from abc import ABC, abstractmethod
from PIL import Image, ImageEnhance
import numpy as np
import elasticdeform
import ssd.utils.train_utils as train_utils

class AugmentImage(ABC):
    
    def __init__(self, img, metadata_key):
        self.landmarks = None
        self.img = img
        self.metadata_key = metadata_key
        self.asset_dir = os.path.join(glb.assets_board_dir, self.metadata_key)
        self.background_img = Image.open(os.path.join(self.asset_dir, 'background.png')).convert('L')
        hyper_params = train_utils.get_hyper_params(glb.ssd_backbone)
        self.aspect_ratios = hyper_params['aspect_ratios'][1]
        self.variances = hyper_params['variances']
      
    @abstractmethod
    def apply(self):
        pass
    
    @abstractmethod
    def save(self, base_filename):
        pass

    def _aspect_ratio(self):
        img = self.img
        aspect_ratio = random.choice(self.aspect_ratios)
        width, height = img.size
        new_width = width
        new_height = round(width / aspect_ratio)
        if new_height > height:
            new_height = height
            new_width = round(new_height * aspect_ratio)
        img = img.resize((new_width, new_height))
        prop_x = new_width / width
        prop_y = new_height / height
        self.img = img
        self._adjust_landmarks(prop_x, prop_y, add=False)
    
    def _variance(self):
        img = self.img
        width, height = img.size
        var_width, var_height = self.variances[2], self.variances[3]
        prop_x = 1 + random.uniform(-var_width, var_width)
        prop_y = 1 + random.uniform(-var_height, var_height)
        img = img.resize((round(width*prop_x), round(height*prop_y)))
        self.img = img
        self._adjust_landmarks(prop_x, prop_y, add=False)    
                              
    def _deform(self):
        img_arr = np.array(self.img)
        alpha = random.uniform(0,3)
        scale = random.randint(1,2)
        displacement_field = np.random.uniform(-alpha, alpha, (2, scale, scale)) 
        img_new = elasticdeform.deform_grid(img_arr, displacement_field, order=1, mode='nearest')
        self.img =Image.fromarray(img_new.astype(np.uint8))
        
    def _brightness(self):
        img = self.img
        enhancer = ImageEnhance.Brightness(img) 
        factor_brightness = random.uniform(0.75, 1.25)
        img = enhancer.enhance(factor_brightness)
        enhancer = ImageEnhance.Contrast(img)
        factor_contrast = random.uniform(0.75, 1.25)
        img = enhancer.enhance(factor_contrast) 
        self.img = img  
        
    def _adjust_landmarks(self, x, y, add=True):
        for k in self.landmarks:
            is_x_coord = True if k in ['left','right'] or k.endswith('_x')else False
            if add:
                if is_x_coord == True:
                    self.landmarks[k] += x
                else:
                    self.landmarks[k] += y
            else:
                if is_x_coord == True:
                    self.landmarks[k] = round(self.landmarks[k] * x)
                else:
                    self.landmarks[k] = round(self.landmarks[k] * y)        