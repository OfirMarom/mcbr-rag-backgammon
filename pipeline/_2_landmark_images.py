import glb
import os
from processing.landmark_image import LandmarkImage
from PIL import Image
from utils import funcs
from tqdm import tqdm
from joblib import Parallel, delayed


funcs.delete_files_in_dir(glb.landmark_images_dir)
funcs.delete_files_in_dir(glb.landmark_data_dir)

image_filenames = os.listdir(glb.board_images_dir)

def apply(image_filename):
    image_path = os.path.join(glb.board_images_dir, image_filename)
    base_filename, ext = os.path.splitext(image_filename)
    gnubg_id, metadata_key = base_filename.split('-')
    img = Image.open(image_path)
    landmark_image = LandmarkImage(img, metadata_key)
    landmark_image.apply()
    landmark_image.save(base_filename)
 
apply(image_filenames[0])
    
Parallel(
    n_jobs=glb.n_jobs, 
    backend='loky')(delayed(apply)(image_filename) for image_filename in tqdm(image_filenames))


