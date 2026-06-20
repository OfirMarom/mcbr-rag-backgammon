import glb
import os
from processing.cases_board_image_to_text import CasesBoardImageToText
from processing.parts_cnn import PartsCNN
from processing.landmarks_cnn import LandmarksCNN

source_filenames = os.listdir(glb.sources_dir)

landmarks_cnn = LandmarksCNN(load_model=True)
parts_cnn = PartsCNN(load_model=True)

for source_filename in source_filenames:
    cases_board_image_to_text = CasesBoardImageToText(source_filename, landmarks_cnn, parts_cnn)
    cases_board_image_to_text.convert()
    
print(CasesBoardImageToText.success_rate())
