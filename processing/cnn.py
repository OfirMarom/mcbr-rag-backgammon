import glb
import random
from abc import ABC, abstractmethod
import tensorflow as tf
from tensorflow.keras.preprocessing import image
import numpy as np
from utils import funcs

class CNN(ABC):
    
    def __init__(self):
        funcs.set_gpu()
        self.batch_size=100
        self.learning_rate = None
        self.epochs = None
        self.model_path = None
        self.model = None
        self.train_image_filenames = None
        self.train_image_filenames = None
                 
    def save(self):
        self.model.save(self.model_path)
        tf.keras.backend.clear_session()
           
    def eval(self, num_batches = None, on_training=False):
        image_filenames = self.train_image_filenames if on_training == True else self.val_image_filenames
        if num_batches is not None:
            image_filenames = image_filenames[0: num_batches * self.batch_size] 
        x, y = self._get_x_and_y(image_filenames)
        preds = self.model.predict(x)
        preds = self._transform_preds(preds)
        return preds, y
    
    def pred(self, img, **kwargs):
        x = self._get_x_single(img, **kwargs)
        preds = self.model.predict(x)
        preds = self._transform_preds(preds)
        return preds[0]
       
    def _transform_preds(self,preds):
        return preds
        
    def _process_img(self, img, **kwargs):
        x = image.img_to_array(img)
        x = x / glb.max_pixel_value
        x = np.expand_dims(x, axis=0)
        return x

    def _image_generator(self, image_filenames, shuffle=True, **kwargs):
        while True:
            if shuffle:
                random.shuffle(image_filenames)
            batch_start = 0
            batch_end = self.batch_size
            while batch_start < len(image_filenames):
                batch_image_filenames = image_filenames[batch_start:batch_end] 
                yield self._get_x_and_y(batch_image_filenames, **kwargs)
                batch_start += self.batch_size
                batch_end += self.batch_size   
    
    @abstractmethod
    def train(self):
        pass

    @abstractmethod
    def _set_model(self):
        pass      
    
    @abstractmethod
    def _get_x_single(self, img, **kwargs):
      pass
  
    @abstractmethod
    def _get_y_single(self, data, **kwargs):
        pass
    
    @abstractmethod
    def _get_x_and_y(self, image_filenames, **kwargs):
        pass
    
    
 