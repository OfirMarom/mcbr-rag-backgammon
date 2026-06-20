import glb
import os
from utils import funcs
from run_pipeline import run_pipeline
from experiments.retrieval_quality._1_get_data import save_run as retreival_quality_save_run
from experiments.generation_quality._1_get_data import save_run as generation_quality_save_run

# start = 3
# end = 3
# for i in range(start-1, end):
#     model_backup_dir = os.path.join(glb.cloud_dir, 'run{}'.format(i))
#     print('run {} started'.format(i+1))
#     test_case_seed = glb.test_case_seeds[i]
#     run_pipeline(test_case_seed)
#     print('pipeline complete')
#     funcs.copy_files_from_dir(glb.model_dir, model_backup_dir)
#     print('copy complete')
#     print('run {} ended'.format(i+1))
  
start = 6
end = 10
for i in range(start-1, end):
    model_backup_dir = os.path.join(glb.cloud_dir, 'run{}'.format(i))
    print('run {} started'.format(i+1))
    test_case_seed = glb.test_case_seeds[i]
    run_pipeline(test_case_seed, model_dir=model_backup_dir)
    print('pipeline complete')
    #retreival_quality_save_run(i)
    #print('retrieval complete')
    generation_quality_save_run(i)
    print('generation complete')
    print('run {} ended'.format(i+1))
    