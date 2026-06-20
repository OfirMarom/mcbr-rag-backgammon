import random
from PIL import Image, ImageDraw, ImageEnhance
from faker import Faker
import glb
import os
import uuid
import math
import elasticdeform
import numpy as np
from utils import funcs

class Page():
    
    faker = Faker()
    can_sentences = faker.sentences(10000)
    board_image_filenames = os.listdir(glb.page_board_images_dir)
    fonts = funcs.get_fonts(5, 25)
  
    def __init__(self):
        self.canvas = None
        self.bboxes = {}
        metadata_key = random.choice(list(glb.board_to_image_metadata.keys()))
        self.asset_dir = os.path.join(glb.assets_board_dir, metadata_key)
        self.background = Image.open(os.path.join(self.asset_dir, 'background.png')).convert('L')
             
    def create(self):
        self._canvas()
        self._text()
        self._rectangles()
        self._paste_boards()
        self._brightness()
        self._deform()
        
       
    def save(self):
        base_filename = str(uuid.uuid4()) 
        json_path = os.path.join(glb.page_data_dir, base_filename + '.json')
        scale_x = glb.page_dim / self.canvas.width
        scale_y = glb.page_dim / self.canvas.height
        for k in self.bboxes:
            bbox = self.bboxes[k]
            x = math.floor(bbox[0] * scale_x) / glb.page_dim
            y = math.floor(bbox[1] * scale_y) / glb.page_dim
            x2 = math.ceil(bbox[2] * scale_x) / glb.page_dim
            y2 = math.ceil(bbox[3] * scale_y) / glb.page_dim
            self.bboxes[k] = [y, x, y2, x2]
        funcs.save_json(self.bboxes, json_path)
        image_path = os.path.join(glb.page_images_dir, base_filename + '.png')
        self.canvas = self.canvas.resize((glb.page_dim, glb.page_dim))
        self.canvas.save(image_path)
        self.canvas.close()
    
    def _rectangles(self):
       canvas = self.canvas
       min_dim_factor=0.5
       max_dim_factor=1.5
       draw = ImageDraw.Draw(canvas)
       num_rects = random.randint(0,4)
       for i in range(0,num_rects):   
           tp = random.randint(0,1)
           if tp == 0:
               x1, y1 = random.randint(0, canvas.width), random.randint(0, canvas.height)
               x2, y2 = random.randint(x1, canvas.width), random.randint(y1, canvas.height)
           else:
               width = int(glb.image_dim * random.uniform(min_dim_factor, max_dim_factor))
               height = int(glb.image_dim * random.uniform(min_dim_factor, max_dim_factor))  
               x1, y1 = random.randint(0,  canvas.width-width), random.randint(0, canvas.height-height)
               x2, y2 = x1 + width, y1 + height
           tp = random.randint(0,1)
           color = random.randint(0, 100)       
           border_width = random.randint(1,10)
           if tp == 0:
               draw.rectangle([x1, y1, x2, y2], outline=color, width=border_width)
           else:    
               draw.rectangle([x1, y1, x2, y2], fill=color, width=border_width)
       self.canvas = canvas    
       
       
           
    def _canvas(self):
        dim =  random.randint(500,900)
        self.canvas = self.background.resize((dim, dim))
                        
    def _text(self):
        draw = ImageDraw.Draw(self.canvas)
        max_paragraphs = 10
        num_paragraphs = random.randint(1, max_paragraphs)
        for i in range(0, num_paragraphs):
            max_sentances = (max_paragraphs - num_paragraphs + 1) * 5
            num_sentences = random.randint(1, max_sentances)
            paragraph = random.sample(Page.can_sentences, num_sentences)
            text = '\n'.join(paragraph)
            color = random.randint(0, 100)
            font = random.choice(Page.fonts)
            x = random.randint(0, self.canvas.width)
            y = random.randint(0, self.canvas.height)
            draw.text((x, y), text, fill=color, font=font)
                
    def _check_rects_intersects(self, rect1, rect2):
       r1_x1, r1_y1, r1_x2, r1_y2 = rect1
       r2_x1, r2_y1, r2_x2, r2_y2 = rect2
       if r1_x1 < r2_x2 and r1_x2 > r2_x1 and r1_y1 < r2_y2 and r1_y2 > r2_y1:
           return True
       else:
           return False 

    def _any_rects_intersect(self, rects, rect):
        any_intersect = False
        for r in rects:
            if self._check_rects_intersects(r, rect):
                any_intersect = True
                break
        return any_intersect
          
    def _get_bbox(self, x, y, img_data):
        width, height = self.canvas.size
        left = x + img_data['left']
        right = x + img_data['right']
        upper = y + img_data['upper']
        lower = y + img_data['lower']
        return [left, upper, right, lower]
        
    def _paste_boards(self):
        canvas = self.canvas
        num_boards = random.randint(0, glb.max_boards_per_page)
        rects = []
        for i in range(0, num_boards):                
            idx = random.randint(0,len(Page.board_image_filenames)-1)
            image_filename = Page.board_image_filenames[idx]
            base_filename, _ = os.path.splitext(image_filename)
            img_path = os.path.join(glb.page_board_images_dir, image_filename)
            img =  Image.open(img_path)
            img_data_path = os.path.join(glb.page_board_data_dir, base_filename + '.json')
            img_data = funcs.open_json(img_data_path)
            count = 0
            while count < 10: 
                count+=1
                x = random.randint(0, canvas.width - img.width) 
                y = random.randint(0, canvas.height - img.height)
                rect = (x, y, x+img.width, y+img.height)
                if not self._any_rects_intersect(rects, rect):
                   rects.append(rect)
                   self.bboxes[i] = self._get_bbox(x, y, img_data)
                   canvas.paste(img, (x, y))
                   break             
        self.canvas = canvas     
        
    def _brightness(self):
        canvas = self.canvas       
        _min = 0.95
        _max = 1.05
        if not self.bboxes:
            _min = 0
        enhancer = ImageEnhance.Brightness(canvas) 
        factor_brightness = random.uniform(_min, _max)
        canvas = enhancer.enhance(factor_brightness)
        enhancer = ImageEnhance.Contrast(canvas)
        factor_contrast = random.uniform(_min, _max)
        canvas = enhancer.enhance(factor_contrast) 
        self.canvas = canvas     

    def _deform(self):
            canvas_arr = np.array(self.canvas)
            alpha = random.uniform(0,3)
            scale = random.randint(1,2)
            displacement_field = np.random.uniform(-alpha, alpha, (2, scale, scale)) 
            canvas_new = elasticdeform.deform_grid(canvas_arr, displacement_field, order=1, mode='nearest')
            self.canvas =Image.fromarray(canvas_new.astype(np.uint8))
        