import glb
import os
from processing.augment_image import AugmentImage
from utils import funcs
import random
from PIL import Image, ImageDraw
from faker import Faker


class LandmarkImage(AugmentImage):
    
    faker = Faker()
    can_sentences = faker.sentences(10000)
    fonts = funcs.get_fonts(8, 20)
                
    def __init__(self, img, metadata_key):
        super().__init__(img, metadata_key)
        self.debug=False
        self.landmarks = glb.init_landmarks[self.metadata_key].copy()
        self.caption_height = 0
        self.off_width = 0
        self.off_imgs = {
            0 : Image.open(os.path.join(self.asset_dir, 'off0.png')),
            1 : Image.open(os.path.join(self.asset_dir, 'off1.png'))
            }                   
      
    def apply(self):
        self._aspect_ratio()
        self._variance()
        self._off()
        self._caption()
        self._crop()
        self._padding()
        self._brightness()
        self._deform()
    

    def save(self, base_filename):
        
        img = self.img
     
        scale_x = glb.image_landmarks_dim / img.width
        scale_y = glb.image_landmarks_dim / img.height
        self._adjust_landmarks(scale_x, scale_y, add=False)
     
        json_path = os.path.join(glb.landmark_data_dir, base_filename + '.json')
        funcs.save_json(self.landmarks, json_path)
            
        img = img.resize((glb.image_landmarks_dim, glb.image_landmarks_dim))
        image_path = os.path.join(glb.landmark_images_dir, base_filename + '.png')
        
        if self.debug:
            coords = funcs.landmarks_to_coords(self.landmarks)
            img = funcs.draw_elipse(img, coords)
           
        img.save(image_path)
             
        self.img = img
        self.img.close()
    
    def _padding(self):
        img = self.img
        width, height = img.size
        left = random.randint(0, 20)
        upper = random.randint(0, 20)
        right = random.randint(0, 20)
        lower = random.randint(0, 20)
        canvas = self.background_img.resize((width+left+right, height+upper+lower))    
        canvas.paste(img, (left, upper))
        self.img = canvas
        self._adjust_landmarks(left, upper)
        
        
    def _caption(self):
        add_caption = random.randint(0, 1)
        if add_caption == 1:
            self.caption_height=20
            img = self.img
            width, height = img.size
            caption_img = self.background_img.resize((width, self.caption_height))
            draw = ImageDraw.Draw(caption_img)
            color = random.randint(0, 100)
            font = random.choice(LandmarkImage.fonts)
            text = random.choice(LandmarkImage.can_sentences)
            x = random.randint(0,  int(caption_img.width/2))
            draw.text((x, 0), text, fill=color, font=font)
            canvas = self.background_img.resize((width, height + self.caption_height))
            canvas.paste(img, (0,0))
            canvas.paste(caption_img, (0, height))
            self.img = canvas

    def _checker_grid(self, player, checker_width, checker_height):
        checker = self.off_imgs[player]
        checker = checker.resize((checker_width, checker_height))
        checker_mask = checker.convert('L').point(lambda x: x > 0 and 255)
        max_rows = 5
        max_per_row = 5
        pad_x = random.randint(0, 5)
        pad_y = random.randint(0, 5) 
        n_rows = random.randint(1, max_rows)
        width = (checker.width + pad_x)*max_rows
        height = (checker.height + pad_y)*max_per_row
        img = self.background_img.resize((width, height))
        x_offset = 0
        for row in range(n_rows):
            y_offset = 0
            n_per_row = random.randint(1, max_per_row)
            for col in range(n_per_row):
                img.paste(checker, (x_offset, y_offset), checker_mask)
                y_offset += checker.height + pad_y
            x_offset += checker.width + pad_x
        return img 
    
    def _off(self):
        add_off = random.randint(0, 1)
        if add_off == 1:
            self.off_width=75
            img = self.img
            width, height = img.size
            off_img = self.background_img.resize((self.off_width, height))
            aspect_ratio = width / height
            
            checker_width = int(width/13) + random.randint(-3, 3)
            checker_height = int(checker_width / aspect_ratio)
            checker_grid0 = self._checker_grid(0, checker_width, checker_height)
            checker_grid0 = checker_grid0.transpose(Image.FLIP_LEFT_RIGHT)
 
            checker_width = int(width/13) + random.randint(-3, 3)
            checker_height = int(checker_width / aspect_ratio)
            checker_grid1 = self._checker_grid(1, checker_width, checker_height)
            checker_grid1 = checker_grid1.rotate(180)
            
            off_x_padding = random.randint(5, 10)
            off_y_padding = random.randint(5, 20)
            off_img.paste(checker_grid0, (off_img.width-checker_grid0.width-off_x_padding, off_y_padding))
            off_x_padding = random.randint(5, 10)
            off_y_padding = random.randint(5, 20)
            off_img.paste(checker_grid1, (off_img.width-checker_grid1.width-off_x_padding, height-checker_grid1.height-off_y_padding))
              
            new_width = off_img.width + width
            canvas = self.background_img.resize((new_width, height))
            canvas.paste(off_img, (0, 0))
            canvas.paste(img, (off_img.width, 0))
            self.img = canvas
            self._adjust_landmarks(off_img.width, 0)
            
            
    def _crop(self):
        img = self.img
        crop_left = random.randint(0, self.off_width)
        crop_upper = random.randint(0, 10)
        crop_lower = random.randint(0, 10 + self.caption_height)
        img = img.crop((crop_left, crop_upper, img.width, img.height - crop_lower))
        self.img = img
        self._adjust_landmarks(-crop_left, -crop_upper)
   