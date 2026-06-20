import glb
import os
import tensorflow as tf
from PIL import Image
from tensorflow.keras.optimizers import Adam 
from tensorflow.keras.models import Model
import tensorflow.keras.layers as layers
from sklearn.model_selection import train_test_split
import numpy as np
from utils import funcs
from processing.cnn import CNN
from tensorflow.keras.callbacks import LearningRateScheduler
from tensorflow.keras.losses import MeanAbsoluteError

class LandmarksCNN(CNN):
    
  
    def __init__(self, load_model=False):
        super().__init__()
        model_name = 'landmarks.keras'
        image_filenames = os.listdir(glb.landmark_images_dir)
        self.model_path = os.path.join(glb.model_dir, model_name)                                 
        self.num_outputs = 6
        self.epochs = 10
        self.learning_rate = 0.0001
        self.center_scale = glb.image_landmarks_dim / 2
        self.train_image_filenames, self.val_image_filenames = train_test_split(image_filenames, 
                                                                                test_size=0.2)
        if load_model == True:
            self.model = tf.keras.models.load_model(self.model_path, compile=False)
        else:
            self._set_model()

    
    def train(self):
               
        train_generator = self._image_generator(self.train_image_filenames, shuffle=True)
        val_generator = self._image_generator(self.val_image_filenames, shuffle=False)

        metric = MeanAbsoluteError()
       
        self.model.compile(optimizer=Adam(learning_rate=self.learning_rate),
                      loss='mse',
                      metrics=[metric],
                      )

        steps_per_epoch_train = len(self.train_image_filenames) // self.batch_size
        steps_per_epoch_val = len(self.val_image_filenames) // self.batch_size

        learning_rate_scheduler = LearningRateScheduler(self._scheduler, verbose=0)

        self.model.fit(train_generator, 
                       epochs=self.epochs,
                       steps_per_epoch=steps_per_epoch_train,
                       validation_data=val_generator,
                       validation_steps=steps_per_epoch_val,
                       callbacks=[learning_rate_scheduler]
                       )
           
    def _scheduler(self, epoch): 
        if epoch <= 1:
            scale = 10
        elif epoch <= 5:
            scale=1
        else:
            scale = 1/10
        return self.learning_rate * scale    
     
    def _transform_preds(self,preds):
        preds[:,0] = self.center_scale + self.center_scale*preds[:,0]
        preds[:,1] = self.center_scale + self.center_scale*preds[:,1]
        preds[:,2] = preds[:,0] + preds[:,0]*preds[:,2]
        preds[:,3] = preds[:,0] + preds[:,0]*preds[:,3]
        preds[:,4] = preds[:,1] + preds[:,1]*preds[:,4]
        preds[:,5] = preds[:,1] + preds[:,1]*preds[:,5]
        return preds
        
    def _set_model(self):
         inputs = layers.Input(shape=(glb.image_landmarks_dim, glb.image_landmarks_dim, 1))
         x = layers.Conv2D(64, kernel_size=(3, 3), activation='relu', strides=(2, 2), padding='same')(inputs) 
         x = layers.Conv2D(64, kernel_size=(3, 3), activation='relu', strides=(2, 2), padding='same')(x)
         x = layers.Conv2D(64, kernel_size=(3, 3), activation='relu', strides=(2, 2), padding='same')(x)
         x = layers.Flatten()(x)
         x = layers.Dense(512, activation='relu')(x)
         x = layers.Dense(256, activation='relu')(x)
         x = layers.Dense(128, activation='relu')(x)
         outputs = layers.Dense(self.num_outputs, activation='linear')(x)
         self.model = Model(inputs=inputs, outputs=outputs)

    def _get_x_single(self, img, **kwargs):
        if img.mode != 'L':
            raise Exception('image must be grayscale')
        if img.width != glb.image_landmarks_dim or img.height != glb.image_landmarks_dim:
            raise Exception('image must have dim {}'.format(str(glb.image_landmarks_dim)))
        return self._process_img(img)
     
    def _get_y_single(self, data, **kwargs):
        y = np.zeros(self.num_outputs)
        y[0] = (data['center_x'] - self.center_scale) / self.center_scale
        y[1] = (data['center_y'] - self.center_scale) / self.center_scale
        y[2] = (data['p1_left_x'] - data['center_x']) / data['center_x']
        y[3] = (data['p6_right_x'] - data['center_x']) / data['center_x']
        y[4] = (data['p1_base_y'] - data['center_y']) / data['center_y'] 
        y[5] = (data['p1_peak_y'] - data['center_y']) / data['center_y']
        return y
   
    def _get_x_and_y(self, image_filenames, **kwargs):
        
        x = []
        y = []
        
        for image_filename in image_filenames:
    
            image_path = os.path.join(glb.landmark_images_dir, image_filename)
            
            base_filename, _ = os.path.splitext(image_filename)
            
            json_filename = base_filename + '.json'
            json_path = os.path.join(glb.landmark_data_dir, json_filename)
            
            data = funcs.open_json(json_path)
            
            img = Image.open(image_path)
           
            x_single = self._get_x_single(img)
            y_single = self._get_y_single(data)

            x.append(x_single)
            y.append(y_single)
            
        return np.vstack(x), np.array(y)