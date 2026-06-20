import glb
import os
from PIL import Image
from utils.board_image_to_object import BoardImageToObject
from processing.parts_cnn import PartsCNN
from processing.landmarks_cnn import LandmarksCNN
import matplotlib.pyplot as plt

in_dir = glb.unit_test_board_images_dir 

landmarks_cnn = LandmarksCNN(load_model=True)
parts_cnn = PartsCNN(load_model=True)

board_image_to_object = BoardImageToObject(landmarks_cnn, parts_cnn)
 
filenames = os.listdir(in_dir)

for filename in filenames:
    image_path = os.path.join(in_dir, filename)
    img = Image.open(image_path)
    plt.imshow(img)
    plt.axis('off')  
    plt.show()
    position = board_image_to_object.convert(img)
    if position is None:
        print('could not convert {}'.format(filename))
        continue
    print(filename)
    position.print()
    