import glb
import os
import bz2
import re

class RolloutData():
    
    def __init__(self, max_lines_per_file=None):
        self.max_lines_per_file = max_lines_per_file
        self.rows = []
    
    def __iter__(self):
        return iter(self.rows)
    
    @property
    def n_rows(self):
        return len(self.rows) 
    
    def get_rows(self, start_index, end_index):
        return self.rows[start_index:end_index]
                  
    def read_files(self):
        self.rows = []
        filenames = ['contact-train-data.bz2', 'crashed-train-data.bz2', 'race-train-data.bz2']
        for filename in filenames:
            path = os.path.join(glb.rollout_dir, filename)
            line_count = 0
            with bz2.open(path, 'rt') as f:
                for line in f:  
                    parts = line.split()
                    _id = parts[0]
                    if not re.match('^[A-P]{20}$', _id):
                        continue
                    row = [_id, [float(parts[1]),
                                 float(parts[2]),
                                 float(parts[3]),
                                 float(parts[4]),
                                 float(parts[5])]
                           ]
                    self.rows.append(row)
                    line_count+=1
                    if self.max_lines_per_file is not None and line_count > self.max_lines_per_file:
                        break
                        
       