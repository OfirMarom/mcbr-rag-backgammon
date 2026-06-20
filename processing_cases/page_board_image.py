import glb
import os
from processing.augment_image import AugmentImage
from utils import funcs


class PageBoardImage(AugmentImage):
    
    def __init__(self, img, metadata_key):
        super().__init__(img, metadata_key)
        self.landmarks = glb.init_border_landmarks[self.metadata_key].copy()
                  
    def apply(self):
        self._aspect_ratio()
        self._variance()
        self._deform()
        
    def save(self, base_filename):
        json_path = os.path.join(glb.page_board_data_dir, base_filename + '.json')
        funcs.save_json(self.landmarks, json_path)
        image_path = os.path.join(glb.page_board_images_dir, base_filename + '.png')
        self.img.save(image_path)
        self.img.close()
    
        
                    