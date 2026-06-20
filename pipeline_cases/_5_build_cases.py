import glb
from utils import funcs
from processing_cases.build_cases_robertie01 import BuildCasesRobertie01
from processing_cases.build_cases_magriel01 import BuildCasesMagriel01
from processing_cases.build_cases_trice01 import BuildCasesTrice01
import random

random.seed(923)

funcs.delete_files_in_dir(glb.cases_dir)

builders = [
            BuildCasesRobertie01(),
            BuildCasesMagriel01(),
            BuildCasesTrice01(),
            ]

for builder in builders:
    builder.build_cases()
    builder.dispose()
