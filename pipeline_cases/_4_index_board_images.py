import glb
import os
from processing.ssd import SSD
from processing_cases.index_board_images import IndexBoardImages
from utils import funcs
import random 

random.seed(502)

funcs.delete_files_in_dir(glb.indexed_board_images_dir)
funcs.delete_files_in_dir(glb.indexed_board_data_dir)

ssd = SSD(load_model=True)

source_filenames = os.listdir(glb.sources_dir)

for source_filename in source_filenames:
    index_board_images = IndexBoardImages(source_filename, ssd)
    index_board_images.source_to_images()   
    index_board_images.index()
    index_board_images.dispose()