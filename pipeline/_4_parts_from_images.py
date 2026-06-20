import os
import glb
from processing.landmarks_cnn import LandmarksCNN
from processing.parts_from_image import PartsFromImage
from PIL import Image
from game.position import Position
from utils import funcs
from tqdm import tqdm
from joblib import Parallel, delayed

funcs.delete_files_in_dir(glb.parts_images_dir)
funcs.delete_files_in_dir(glb.parts_data_dir)

cnn = LandmarksCNN(load_model=True)

image_filenames = cnn.val_image_filenames

def apply(image_filename):
    image_path = os.path.join(glb.landmark_images_dir, image_filename)
    img = Image.open(image_path)  
    base_filename, ext = os.path.splitext(image_filename)
    gnubg_id, metadata_key = base_filename.split('-')
    position = Position(gnubg_id=gnubg_id)  
    landmarks_path = os.path.join(glb.landmark_data_dir, base_filename + '.json')
    landmarks = funcs.open_json(landmarks_path)
    parts_from_image = PartsFromImage(img, landmarks, position=position, apply_random_padding=True)
    parts_from_image.convert()
    parts_from_image.balance_empty()
    parts_from_image.save(base_filename)

Parallel(
    n_jobs=glb.n_jobs, 
    backend='loky')(delayed(apply)(image_filename) for image_filename in tqdm(image_filenames))
