import glb
import subprocess
import gc
from utils import funcs


def run_pipeline(test_case_seed, model_dir=None):
    
    
    funcs.delete_files_in_dir(glb.model_dir)
    if model_dir is not None:
        funcs.copy_files_from_dir(model_dir, glb.model_dir) 
    
    subprocess.run(['python', r'pipeline_cases\_5_build_cases.py'], check=True)
    gc.collect()
    subprocess.run(['python', r'pipeline_cases\_6_label_cases.py'], check=True)
    gc.collect()
    
    if model_dir is None:
        subprocess.run(['python', r'pipeline\_1_images_from_positions.py'], check=True)
        gc.collect()
        subprocess.run(['python', r'pipeline\_2_landmark_images.py'], check=True)
        gc.collect()
        subprocess.run(['python', r'pipeline\_3_landmarks_cnn.py'], check=True)
        gc.collect()
        subprocess.run(['python', r'pipeline\_4_parts_from_images.py'], check=True)
        gc.collect()
        subprocess.run(['python', r'pipeline\_5_parts_cnn.py'], check=True)
        gc.collect()
        subprocess.run(['python', r'pipeline\_6_latent_training_data.py'], check=True)
        gc.collect()
        subprocess.run(['python', r'pipeline\_7_latent_nn.py'], check=True)
        gc.collect()
        
    subprocess.run(['python', r'pipeline\_8_cases_board_images_to_text.py'], check=True)
    gc.collect()
    subprocess.run(['python', r'pipeline\_9_cases_latent.py'], check=True)
    gc.collect()
    subprocess.run(['python', r'pipeline\_10_set_test_cases.py', str(test_case_seed)], check=True)
    gc.collect()
