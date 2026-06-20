import glb
import os
import tensorflow as tf
from PIL import Image
from tensorflow.keras.optimizers import Adam 
from tensorflow.keras.models import Model
import tensorflow.keras.layers as layers
from sklearn.model_selection import train_test_split
import numpy as np
from processing.cnn import CNN
from tensorflow.keras.callbacks import LearningRateScheduler
from utils import funcs

class PartsCNN(CNN):
    
    def __init__(self, load_model=False):
        super().__init__()
        model_name = 'parts.keras'
        image_filenames = os.listdir(glb.parts_images_dir)
        self.model_path = os.path.join(glb.model_dir, model_name)                                 
        self.num_classes = glb.image_max_checkers+1
        self.epochs = 10
        self.learning_rate = 0.0001
        self.train_image_filenames, self.val_image_filenames = train_test_split(image_filenames, 
                                                                                test_size=0.2)
        if load_model == True:
            self.model = tf.keras.models.load_model(self.model_path, compile=False)
        else:
            self._set_model()

    def _scheduler(self, epoch): 
        if epoch <= 1:
            scale = 10
        elif epoch <=5:
            scale = 1
        else:
            scale = 1/10
        return self.learning_rate * scale   
                   
        
    def train(self):
               
        train_generator = self._image_generator(self.train_image_filenames, shuffle=True)
        val_generator = self._image_generator(self.val_image_filenames, shuffle=False)

        self.model.compile(optimizer=Adam(learning_rate=self.learning_rate),
                      loss='categorical_crossentropy',
                      metrics=['accuracy'],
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
    

   
    def pred(self, imgs, cats):
        x = []
        ohe_cat = []
        for i, img in enumerate(imgs):
            x_single, ohe_cat_single = self._get_x_single(img, cat=cats[i])
            x.append(x_single)
            ohe_cat.append(ohe_cat_single)
        preds = self.model.predict([np.vstack(x), np.vstack(ohe_cat)])
        preds = self._transform_preds(preds)
        return preds
        
    def _set_model(self):
           
        image_inputs = layers.Input(shape=(glb.image_part_height, glb.image_part_width, 1))
        part_inputs = layers.Input(shape=len(glb.BoardPartCats))
       
        x = layers.Conv2D(64, kernel_size=(3, 3), activation='relu')(image_inputs)
        x = layers.BatchNormalization()(x)
        x = layers.MaxPooling2D(pool_size=(2, 2))(x)
        
        x = layers.Conv2D(64, kernel_size=(3, 3), activation='relu')(x)
        x = layers.BatchNormalization()(x)
        x = layers.MaxPooling2D(pool_size=(2, 2))(x)
        
        x = layers.Conv2D(64, kernel_size=(3, 3), activation='relu')(x)
        x = layers.BatchNormalization()(x)
        x = layers.MaxPooling2D(pool_size=(2, 2))(x)
          
        x = layers.Flatten()(x)
         
        x = layers.concatenate([x, part_inputs])
               
        x = layers.Dense(512, activation='relu')(x)
        x = layers.Dense(256, activation='relu')(x)      
        x = layers.Dense(128, activation='relu')(x)
              
        outputs = []
        for i in range(0,2):
            y = layers.Dense(self.num_classes, activation='softmax')(x) 
            y = layers.Reshape((1, self.num_classes))(y)
            outputs.append(y)
            
        outputs = layers.concatenate(outputs, axis=1)
        
        self.model = Model(inputs=[image_inputs, part_inputs], outputs=outputs)


    def _get_x_single(self, img, **kwargs):
        if img.mode != 'L':
            raise Exception('image must be grayscale')
        if img.width != glb.image_part_width or img.height != glb.image_part_height:
            raise Exception('image must have dim {} x {}'.format(str(glb.image_part_width),str(glb.image_part_height)))
        img = self._process_img(img)
        
        cat = kwargs['cat']
        ohe_cat = [0] * len(glb.BoardPartCats)
        if cat == glb.BoardPartCats.point:
            ohe_cat[0]=1
        elif cat == glb.BoardPartCats.bar:
            ohe_cat[1]=1
        else:
            raise Exception('part category not valid')
        
        ohe_cat = np.expand_dims(ohe_cat, axis=0)
            
        return img, ohe_cat
        
    
    def _get_y_single(self, data, **kwargs):
        y = []
        o1 = [0] * self.num_classes
        o2 = [0] * self.num_classes
        o1[data['p0']] = 1
        o2[data['p1']] = 1
        y.append(o1)
        y.append(o2)
        return y
   
    def _get_x_and_y(self, image_filenames, **kwargs):
        
        x = []
        ohe_cat = []
        y = []
        
        for image_filename in image_filenames:
    
            image_path = os.path.join(glb.parts_images_dir, image_filename)
            
            base_filename, _ = os.path.splitext(image_filename)
            
            cat =  glb.BoardPartCats.point
            if base_filename.endswith('_bar'):
                cat = glb.BoardPartCats.bar
                
            json_filename = base_filename + '.json'
            json_path = os.path.join(glb.parts_data_dir, json_filename)
            
            data = funcs.open_json(json_path)
            
            img = Image.open(image_path)
               
            x_single, ohe_cat_single = self._get_x_single(img, cat=cat)
            y_single = self._get_y_single(data)

            x.append(x_single)
            ohe_cat.append(ohe_cat_single)
            y.append(y_single)
            
        return [np.vstack(x), np.vstack(ohe_cat)] , np.array(y)
            