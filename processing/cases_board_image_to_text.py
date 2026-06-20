import glb
import os
from utils import funcs
from utils.board_image_to_object import BoardImageToObject
from PIL import Image

class CasesBoardImageToText():
    
    success = 0
    total = 0
  
    def success_rate():
        if CasesBoardImageToText.total == 0:
            return 0
        return CasesBoardImageToText.success / CasesBoardImageToText.total
  
    def __init__(self, source_filename, landmarks_cnn, parts_cnn):
        self.source_filename = source_filename
        self.landmarks_cnn = landmarks_cnn
        self.parts_cnn = parts_cnn
              
    def convert(self):
        case_filenames = os.listdir(glb.cases_dir)
        for case_filename in case_filenames:
            case_path = os.path.join(glb.cases_dir, case_filename)
            _case = funcs.open_json(case_path)
            if _case['source_filename'] != self.source_filename:
                continue
            CasesBoardImageToText.total+=1
            img_filename = _case['img_filename']
            img_path = os.path.join(glb.indexed_board_images_dir, img_filename)
            img = Image.open(img_path)
            board_image_to_object = BoardImageToObject(self.landmarks_cnn, self.parts_cnn)
            position = board_image_to_object.convert(img) 
            if position is None:
                print('could not convert image to valid position for case {}'.format(case_filename))
                continue
            CasesBoardImageToText.success+=1
            _case['gnubg_id_before'] = position.to_gnubg_id()
            self._save(_case, case_filename) 
            
                
    def _save(self, _case, case_filename):
        case_path = os.path.join(glb.cases_dir, case_filename)
        funcs.save_json(_case, case_path)