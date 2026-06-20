import glb
import os
from processing_cases.label_cases import LabelCases

source_filenames = os.listdir(glb.sources_dir)

for source_filename in source_filenames:
   label_cases = LabelCases(source_filename)
   label_cases.assign()
   
print(LabelCases.success_rate())   