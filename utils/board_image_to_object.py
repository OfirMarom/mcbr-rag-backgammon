import glb
from utils import funcs
from game.position import Position
from processing.parts_from_image import PartsFromImage

class BoardImageToObject():
    
    def __init__(self, landmarks_cnn, parts_cnn):
        self.landmarks_cnn = landmarks_cnn
        self.parts_cnn = parts_cnn
        
    def convert(self, img):
        img_landmarks = img.convert('L')
        img_landmarks = img_landmarks.resize((glb.image_landmarks_dim, glb.image_landmarks_dim))
        landmarks_pred =  self.landmarks_cnn.pred(img_landmarks)
        landmarks = funcs.landmarks_pred_to_dict(landmarks_pred)
        parts_from_image = PartsFromImage(img_landmarks, landmarks, apply_random_padding=False)
        parts_from_image.convert()
        
        parts = parts_from_image.parts
        part_imgs = []
        part_cats = []
        for k in parts:
            part_img = parts[k]
            part_img = part_img.resize((glb.image_part_width, glb.image_part_height))
            part_imgs.append(part_img)
            if k == glb.BoardPartCats.bar:    
                part_cats.append(glb.BoardPartCats.bar)
            else:
                part_cats.append(glb.BoardPartCats.point)
        
        parts_pred_prob = self.parts_cnn.pred(part_imgs, cats=part_cats)
        parts_pred = {}
        for i, k in enumerate(parts):
            parts_pred[k] = funcs.parts_pred_to_dict(parts_pred_prob[i], k)
            
        position = Position(parts=parts_pred)
        
        if not position.is_valid():
            return None
        
        return position
        
                        
       