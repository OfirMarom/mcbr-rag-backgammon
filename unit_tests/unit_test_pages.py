import glb
from processing.ssd import SSD

ssd = SSD(load_model=True)
 
pred_bboxes = ssd.pred(glb.unit_test_pages_dir, draw_predictions=True)  

  