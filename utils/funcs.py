import glb
import os
import shutil
import tensorflow as tf
from PIL import ImageDraw, ImageFont
import uuid
import string
import random
import numpy as np
import json
import matplotlib.font_manager as fm

def set_gpu(set_tf_gpu_allocator=True, set_virtual_device_configuration=True):
    if set_tf_gpu_allocator:
        os.environ['TF_GPU_ALLOCATOR'] = 'cuda_malloc_async'
    gpus = tf.config.list_physical_devices('GPU')
    if len(gpus)==0:
        print('GPU NOT SET!!!')
    for gpu in gpus:
        try:
            if not tf.config.experimental.get_memory_growth(gpu):
                tf.config.experimental.set_memory_growth(gpu, True)
                if set_virtual_device_configuration:
                    tf.config.experimental.set_virtual_device_configuration(
                        gpu,
                        [tf.config.experimental.VirtualDeviceConfiguration(memory_limit=1024*5)]
                    )
                logical_gpus = tf.config.experimental.list_logical_devices('GPU')
                print(len(gpus), 'Physical GPUs,', len(logical_gpus), 'Logical GPUs')
        except RuntimeError as e:
            print(e)              

def open_json(path):
    with open(path, 'r') as file:
        data = json.load(file)
    return data  
    
def save_json(d, path):
    data = json.dumps(d, indent=4)
    with open(path, 'w') as f:
        f.write(data)    
        f.flush()
        os.fsync(f.fileno())

def get_fonts(min_size, max_size, max_fonts=None):
    fonts = []
    font_paths = fm.findSystemFonts(fontpaths=None, fontext='ttf')
    if max_fonts is not None:
        font_paths =  font_paths[0:max_fonts]
    for font_size in range(min_size, max_size):
        for font_path in font_paths:
            try:
                font = ImageFont.truetype(font_path, font_size)
                fonts.append(font)
            except Exception as e:
                print(e)
    return fonts
            
def gnubg_base16_to_bytes(encoded_str):
    value = 0
    for char in encoded_str:
        value = value * 16 + glb.base16_gnubg_to_int[char]
    num_bytes = (value.bit_length() + 7) // 8
    decoded_bytes = value.to_bytes(num_bytes, 'big')
    if len(decoded_bytes) < 10:
        decoded_bytes = b'\x00' * (10 - len(decoded_bytes)) + decoded_bytes
    elif len(decoded_bytes) > 10:
        raise ValueError('Decoded bytes exceed expected length of 10.')
    return decoded_bytes

def delete_files_in_dir(_dir):
    filenames = os.listdir(_dir)
    if not os.path.exists(_dir):
        return
    for filename in filenames:
        path = os.path.join(_dir, filename)
        if os.path.isfile(path):
            os.remove(path)
            
def copy_files_from_dir(src_dir, dest_dir):
    for item in os.listdir(src_dir):
        src_file = os.path.join(src_dir, item)
        if os.path.isfile(src_file):
            dest_file = os.path.join(dest_dir, item)
            try:
                shutil.copy(src_file, dest_file)
            except Exception as e:
                raise e            

def draw_elipse(img, coords):
    draw = ImageDraw.Draw(img)
    for c in coords:
        draw.ellipse((c[0] - 2, c[1] - 2, c[0] + 2, c[1] + 2), fill='red')
    return img   
            
def landmarks_to_coords(landmarks):
    coords = []
    coords.append((landmarks['center_x'], landmarks['center_y']))
    coords.append((landmarks['p1_left_x'], landmarks['p1_base_y']))
    coords.append((landmarks['p6_right_x'], landmarks['p1_base_y']))
    coords.append((landmarks['p1_left_x'], landmarks['p1_peak_y']))
    return coords 

def landmarks_pred_to_dict(pred, new_dim = None):        
    landmarks = next(iter(glb.init_landmarks.values())).copy()
    count = 0
    for k in landmarks:
        landmark = pred[count]
        if new_dim is not None:
            if k.endswith('_x'):
               landmark *= new_dim[0] / glb.image_landmarks_dim
            elif k.endswith('_y'):
               landmark *= new_dim[1] / glb.image_landmarks_dim 
        landmarks[k] = round(landmark)
        count += 1
    return landmarks

 
def parts_pred_to_dict(pred, cat):
    argmax = pred.argmax(axis=1)
    a0 = int(argmax[0])
    a1 = int(argmax[1])
    d = { 
          'p0': a0,
          'p1': a1
        }
    if cat == glb.BoardPartCats.point and a0 > 0 and a1 > 0:
        print('warning: point contains both player checkers {}'.format(cat))
        if pred[0][a0] > pred[1][a1]:
            d = { 
                  'p0': a0,
                  'p1': 0
                }
        elif pred[1][a1] > pred[0][a0]:
            d = { 
                  'p0': 0,
                  'p1': a1
                }
        else:
            raise Exception('probabilities are equal so prediction is invalid')
    return d

def ssd_pred_to_bbox(pred, new_dim=None, padding=None):
    mask = np.any(pred != 0, axis=1)
    pred = pred[mask]
    pred[:, [0, 1]] = pred[:, [1, 0]]
    pred[:, [2, 3]] = pred[:, [3, 2]]
    if padding is not None:
        pred[:,0] = np.maximum(pred[:, 0] - padding, 0)
        pred[:,1] = np.maximum(pred[:, 1] - padding, 0)
        pred[:,2] = np.minimum(pred[:, 2] + padding, glb.page_dim)
        pred[:,3] = np.minimum(pred[:, 3] + padding, glb.page_dim)
    if new_dim is not None:
        scale_x = new_dim[0] / glb.page_dim
        scale_y = new_dim[1] / glb.page_dim
        pred[:,0] = pred[:,0] * scale_x
        pred[:,1] = pred[:,1] * scale_y
        pred[:,2] = pred[:,2] * scale_x
        pred[:,3] = pred[:,3] * scale_y
    pred = np.ceil(pred).astype(int)    
    return pred

def random_string(length=10):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))     

def get_uuid(name):
    name = name + '_' + random_string()
    u = uuid.uuid5(glb.uuid_namespace, name)
    return str(u)
    