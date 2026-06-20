import os
import tensorflow as tf
from PIL import Image
import numpy as np
import json


def preprocessing(image_data, final_height, final_width):
    """Image resizing operation handled before batch operations.
    inputs:
        image_data = tensorflow dataset image_data
        final_height = final image height after resizing
        final_width = final image width after resizing

    outputs:
        img = (final_height, final_width, channels)
        gt_boxes = (gt_box_size, [y1, x1, y2, x2])
        gt_labels = (gt_box_size)
    """
    img = image_data['image'][1]
    gt_boxes = image_data['json'][1]
    gt_labels = image_data['json'][2]
    img = tf.image.convert_image_dtype(img, tf.float32)
    img.set_shape((final_height, final_width, 3))
    return img, gt_boxes, gt_labels


def split(image_files, json_files):
    
    num_samples = len(image_files)
    num_val_samples = int(0.2 * num_samples)
    num_train_samples = num_samples - num_val_samples

    train_image_files = image_files.take(num_train_samples)
    val_image_files = image_files.skip(num_train_samples)
    
    train_json_files = json_files.take(num_train_samples)
    val_json_files = json_files.skip(num_train_samples)
    
    return train_image_files, val_image_files, train_json_files, val_json_files
        

def get_train_val_datasets(img_size,image_dir, json_dir):
    image_files = tf.data.Dataset.list_files(os.path.join(image_dir, "*.png"), seed=1, shuffle=True)
    json_files = tf.data.Dataset.list_files(os.path.join(json_dir, "*.json"), seed=1, shuffle=True)
    train_image_files, val_image_files, train_json_files, val_json_files = split(image_files, json_files)
    train_dataset = get_dataset(img_size,train_image_files, train_json_files)
    val_dataset = get_dataset(img_size,val_image_files, val_json_files)
    return train_dataset, val_dataset
    
    

def get_test_dataset(img_size, image_dir):
    image_files = tf.data.Dataset.list_files(os.path.join(image_dir, "*.png"), seed=None, shuffle=False)
    test_dataset = get_dataset(img_size,image_files, None)
    return test_dataset
   
    
def get_dataset(img_size,image_files, json_files):
      
    """Get tensorflow dataset split and info.
    inputs:
        name = name of the dataset, voc/2007, voc/2012, etc.
        split = data split string, should be one of ["train", "validation", "test"]
        data_dir = read/write path for tensorflow datasets

    outputs:
        dataset = tensorflow dataset split
        info = tensorflow dataset info
  
    """
      
    def parse_image(file_path):
        path = file_path.numpy().decode('utf-8')
        with Image.open(path) as img:
            if img.mode != 'RGB':
                img = img.convert('RGB')
            if img.size != (img_size,img_size):    
                img = img.resize((img_size,img_size))
            img = tf.convert_to_tensor(np.array(img), dtype=tf.uint8)
            return file_path, img
    
    def parse_image_wrapper(file_path):
        return tf.py_function(parse_image, [file_path], [tf.string, tf.uint8])
    
    image_dataset = image_files.map(parse_image_wrapper)
    
    def parse_json(file_path):
        path = file_path.numpy().decode('utf-8')
        if not path.endswith('.json'):
            boxes = np.empty((0, 4), dtype=np.float32)
            labels = np.empty((0,), dtype=np.int32)  
            return  file_path, boxes, labels
        with open(path, "r") as f:
            data = json.load(f)
            if data:
                boxes = [data[k] for k in data]
                labels = [1 for _ in data]
            else:
                boxes = np.empty((0, 4), dtype=np.float32)
                labels = np.empty((0,), dtype=np.int32)  
            return  file_path, boxes, labels
        
    def parse_json_wrapper(file_path):
        return tf.py_function(parse_json, [file_path], [tf.string, tf.float32, tf.int32])
    
    
    if json_files is None:
        json_dataset = image_files.map(parse_json_wrapper)     
    else:
        json_dataset = json_files.map(parse_json_wrapper)
        
    dataset = tf.data.Dataset.zip((image_dataset, json_dataset))
        
    def combine_elements(image, json):
        return {"image": image, "json": json}

    dataset = dataset.map(combine_elements)    

    return dataset

def get_labels(info):
    """Get label names list.
    inputs:
        info = tensorflow dataset info

    outputs:
        labels = [labels list]
    """
    return info.features["labels"].names

def get_data_types():
    """Generating data types for tensorflow datasets.
    outputs:
        data types = output data types for (images, ground truth boxes, ground truth labels)
    """
    return (tf.float32, tf.float32, tf.int32)

def get_data_shapes():
    """Generating data shapes for tensorflow datasets.
    outputs:
        data shapes = output data shapes for (images, ground truth boxes, ground truth labels)
    """
    return ([None, None, None], [None, None], [None,])

def get_padding_values():
    """Generating padding values for missing values in batch for tensorflow datasets.
    outputs:
        padding values = padding values with dtypes for (images, ground truth boxes, ground truth labels)
    """
    return (tf.constant(0, tf.float32), tf.constant(0, tf.float32), tf.constant(-1, tf.int32))


