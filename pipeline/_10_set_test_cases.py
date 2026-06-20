import glb
import os
import sys
import random
from utils import funcs


seed = int(sys.argv[1])  
random.seed(seed)

filenames = os.listdir(glb.cases_dir)
can_cases = {}
for i, filename in enumerate(filenames):   
    case_id, _ = os.path.splitext(filename)
    path = os.path.join(glb.cases_dir, filename)
    _case = funcs.open_json(path) 
    if 'is_test' in _case:
        del _case['is_test']    
        funcs.save_json(_case, path) 
    if 'label' in _case and 'latents' in _case:
        can_cases[filename] = _case
        

test_case_filenames = random.sample(sorted(list(can_cases.keys())), glb.n_test_cases)

for filename in test_case_filenames:
    _case = can_cases[filename]
    _case['is_test'] = True
    path = os.path.join(glb.cases_dir, filename)
    funcs.save_json(_case, path)       