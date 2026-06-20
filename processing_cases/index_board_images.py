import glb
import os
from pdf2image import convert_from_path
import fitz
from PIL import Image
from utils import funcs

class IndexBoardImages():
    
    def __init__(self, source_filename, ssd):
        self.source_filename = source_filename
        self.ssd = ssd
        self.source_path = os.path.join(glb.sources_dir, self.source_filename)
        self.source = fitz.open(self.source_path)  
      
    def dispose(self):
        self.source.close()
        
    def source_to_images(self): 
        funcs.delete_files_in_dir(glb.temp_source_images_dir)
        page_images = convert_from_path(self.source_path)
        for i, page_img in enumerate(page_images):
            filename = '{}.png'.format(str(i))
            image_path = os.path.join(glb.temp_source_images_dir, filename)
            page_img = page_img.convert('L')
            page_img.save(image_path)
            page_img.close()
    
    def index(self):
        ssd_preds = self.ssd.pred(glb.temp_source_images_dir) 
        image_filenames = list(ssd_preds.keys())    
        image_filenames = sorted(image_filenames, key = lambda x: int(os.path.splitext(x)[0]))
        for image_filename in image_filenames:
            base_filename, ext = os.path.splitext(image_filename)
            page_index = int(base_filename)
            print('indexing source {} page index {}'.format(self.source_filename, str(page_index)))
            page = self.source.load_page(page_index)
            image_path = os.path.join(glb.temp_source_images_dir, image_filename)
            img =  Image.open(image_path)
            scale_x = page.rect[2] / img.width
            scale_y = page.rect[3] / img.height
            ssd_pred = ssd_preds[image_filename]
            preds = self._pred_boards(img, ssd_pred, new_dim = (scale_x, scale_y))
            for pred in preds:
                bounding_box = pred[0]
                board_img = pred[1]
                index_id = funcs.get_uuid(self.__class__.__name__)
                self._save_board_img(index_id, board_img)
                self._save_json(index_id, page_index, bounding_box)
        
        
    def _pred_boards(self, img, ssd_pred, new_dim = None):
        bounding_boxes = funcs.ssd_pred_to_bbox(ssd_pred, new_dim=(img.width, img.height), padding=2)
        preds = []
        for bounding_box in bounding_boxes:
            x1, y1, x2, y2 = bounding_box
            board_img = img.crop((x1, y1, x2, y2))
            if new_dim is not None:  
                bounding_box[0] = bounding_box[0] * new_dim[0]
                bounding_box[1] = bounding_box[1] * new_dim[1]
                bounding_box[2] = bounding_box[2] * new_dim[0]
                bounding_box[3] = bounding_box[3] * new_dim[1]
            preds.append((bounding_box, board_img))
        return preds

        
    def _save_board_img(self, index_id, board_img):
        save_path = os.path.join(glb.indexed_board_images_dir, index_id + '.png')
        board_img.save(save_path)
        
    def _save_json(self, index_id, page_index, bounding_box):
        d = {}
        d['source_filename'] = self.source_filename
        d['page_index'] = page_index
        d['bounding_box'] = [int(c) for c in bounding_box]
        save_path = os.path.join(glb.indexed_board_data_dir, index_id + '.json')
        funcs.save_json(d, save_path)