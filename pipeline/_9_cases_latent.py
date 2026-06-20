import glb
import os
from utils import funcs
from processing.cases_latent import CasesLatent
from processing.latent_nn import LatentNN


filenames = os.listdir(glb.cases_dir)
for filename in filenames:   
    case_id, _ = os.path.splitext(filename)
    path = os.path.join(glb.cases_dir, filename)
    _case = funcs.open_json(path)
    if 'latents' in _case:
        del _case['latents']
        funcs.save_json(_case, path)
        
source_filenames = os.listdir(glb.sources_dir)
for weights in glb.latent_weights:
    latent_nn = None
    if weights is not None:
        latent_nn = LatentNN(weights, load_model=True)
    source_filenames = os.listdir(glb.sources_dir)
    for source_filename in source_filenames: 
        cases_latent = CasesLatent(source_filename, latent_nn)
        cases_latent.update()
        cases_latent.save()