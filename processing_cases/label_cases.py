import glb
import os
from utils import funcs

class LabelCases():
        
    success = 0
    total = 0
    
    def success_rate():
        if LabelCases.total == 0:
            return 0
        return LabelCases.success / LabelCases.total
    
    def __init__(self, source_filename):
        self.source_filename = source_filename
        self.tbc = glb.tables_of_contents[source_filename]
    
    def _find_label(self, page_index):
        for _range in self.tbc:
            if page_index >= _range[0] and page_index <= _range[1]:
                val = self.tbc[_range]
                if isinstance(val, tuple):
                    return val[1]
        return None    
                  
    def assign(self):
        filenames = os.listdir(glb.cases_dir)
        for filename in filenames:
            case_path = os.path.join(glb.cases_dir, filename)
            _case = funcs.open_json(case_path)
            if _case['source_filename'] != self.source_filename:
                continue
            LabelCases.total+=1
            page_index = _case['img_page_index']
            label = self._find_label(page_index)
            if label is None:
                print('could not find label for case {}'.format(filename))
                continue
            LabelCases.success+=1
            _case['label'] = label
            self._save(filename, _case)
        
    def _save(self, filename, _case):
        save_path = os.path.join(glb.cases_dir, filename)
        funcs.save_json(_case, save_path)    
        
            
        
        