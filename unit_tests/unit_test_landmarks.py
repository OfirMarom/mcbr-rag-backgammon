from processing.landmarks_cnn import LandmarksCNN
import glb
import os
from PIL import Image
from utils import funcs

in_dir = glb.unit_test_board_images_dir
out_dir = glb.unit_test_landmarks_dir

funcs.delete_files_in_dir(out_dir)

cnn = LandmarksCNN(load_model=True)
 
filenames = os.listdir(in_dir)

for filename in filenames:
    image_path = os.path.join(in_dir, filename)
    base_filename, ext = os.path.splitext(filename)
    img = Image.open(image_path)
    img_landmarks = img.convert('L')
    img_landmarks = img_landmarks.resize((glb.image_landmarks_dim, glb.image_landmarks_dim))
    pred =  cnn.pred(img_landmarks)
    landmarks = funcs.landmarks_pred_to_dict(pred, new_dim = (img.width, img.height))
    coords = funcs.landmarks_to_coords(landmarks)
    img = funcs.draw_elipse(img, coords)
    img.save(os.path.join(out_dir, filename))