import glb
from joblib import Parallel, delayed
from processing_cases.page import Page
from tqdm import tqdm
from utils import funcs

funcs.delete_files_in_dir(glb.page_images_dir)
funcs.delete_files_in_dir(glb.page_data_dir)

n_pages = 100000

def apply(_):
    page = Page()
    page.create()
    page.save()

apply(0)

Parallel(
    n_jobs=glb.n_jobs, 
    backend='loky')(delayed(apply)(_) for _ in  tqdm(range(n_pages)))

 