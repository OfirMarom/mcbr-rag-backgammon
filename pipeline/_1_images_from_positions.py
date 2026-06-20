import glb
from game.position import Position
from processing.image_from_position import ImageFromPosition
from utils import funcs
from tqdm import tqdm
from joblib import Parallel, delayed


funcs.delete_files_in_dir(glb.board_images_dir)

def apply(_):
    position = Position.generate_random_position()
    image_from_position = ImageFromPosition(position)
    image_from_position.convert()     
    image_from_position.save()
  
apply(0)
    
Parallel(
    n_jobs=glb.n_jobs, 
    backend='loky')(delayed(apply)(_) for _ in tqdm(range(120000)))
