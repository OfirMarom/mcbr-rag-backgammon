from processing.parts_cnn import PartsCNN
import glb
import os
from PIL import Image
from utils import funcs
import matplotlib.pyplot as plt

in_dir = glb.unit_test_part_images_dir

cnn = PartsCNN(load_model=True)

filenames = os.listdir(in_dir)

cat = glb.BoardPartCats.bar

for filename in filenames:
    image_path = os.path.join(in_dir, filename)
    base_filename, ext = os.path.splitext(filename)
    img = Image.open(image_path)
    img = img.convert('L')
    img = img.resize((glb.image_part_width, glb.image_part_height))
    pred =  cnn.pred([img],[cat])
    parts_pred = funcs.parts_pred_to_dict(pred[0], cat)
    print(filename)
    print(parts_pred)
    plt.imshow(img)
    plt.axis('off')  
    plt.show()
    

