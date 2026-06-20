import os
import glb
from processing_cases.page_board_image import PageBoardImage
from PIL import Image
import random
from tqdm import tqdm
from joblib import Parallel, delayed
from utils import funcs

funcs.delete_files_in_dir(glb.page_board_images_dir)
funcs.delete_files_in_dir(glb.page_board_data_dir)

image_filenames = os.listdir(glb.board_images_dir)
sample_size = int(len(image_filenames) * 0.25)
image_filenames = random.sample(image_filenames, sample_size)

def apply(image_filename):
    image_path = os.path.join(glb.board_images_dir, image_filename)
    base_filename, ext = os.path.splitext(image_filename)
    gnubg_id, metadata_key = base_filename.split('-')
    img = Image.open(image_path)
    page_board_image = PageBoardImage(img, metadata_key)
    page_board_image.apply()
    page_board_image.save(base_filename)

apply(image_filenames[0])
    
Parallel(
    n_jobs=glb.n_jobs, 
    backend='loky')(delayed(apply)(image_filename) for image_filename in tqdm(image_filenames))




  