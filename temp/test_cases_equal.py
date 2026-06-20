import glb
import os
from utils import funcs

def get_test_cases(_dir):
    cases = {}
    filenames = os.listdir(_dir)
    for filename in filenames:
        path = os.path.join(_dir, filename)
        _case = funcs.open_json(path)
        cases[filename] = _case
    return cases    

cases1 = get_test_cases(glb.cases_dir)

cases2 = get_test_cases( r'gitignore\cases2')

for filename in cases1:
    case1 = cases1[filename]
    case2 = cases2[filename]
    
    if case1 != case2:
        print(filename)