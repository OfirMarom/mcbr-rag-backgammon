import glb
from processing.latent_training_data import LatentTrainingData
from utils import funcs

funcs.delete_files_in_dir(glb.latent_training_dir)

latent_training_data = LatentTrainingData(parallel=True)
latent_training_data.process()