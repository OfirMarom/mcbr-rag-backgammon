import glb
import os
import numpy as np
import pickle
from utils import funcs
from processing.latent import Latent
from sklearn.model_selection import train_test_split
from tensorflow.keras.callbacks import LearningRateScheduler
from tensorflow.keras import layers
from tensorflow.keras.models import Model
from tensorflow.keras.losses import categorical_crossentropy, binary_crossentropy
from tensorflow.keras.optimizers import Adam
import tensorflow as tf

class LatentNN(Latent):
    
    def __init__(self, weights, perc_test=None, load_model=False):
         funcs.set_gpu(set_tf_gpu_allocator=False, set_virtual_device_configuration=True)
         model_name = 'latent_{}_{}.keras'.format(weights[0], weights[1])
         self.weights=weights
         self.perc_test = perc_test
         self.learning_rate = 0.001
         self.epochs = 10
         self.batch_size = 128
         self.model_path = os.path.join(glb.model_dir, model_name)   
         self.model = None
         self.dataset_train = None
         self.dataset_test = None
         self.n_position = None
         self.n_value = None
         self.steps_per_epoch_train = None
         self.steps_per_epoch_test = None
         self.latent_model = None
         if load_model == True:
             self._load_model()
            
    def _load_model(self):
        self.model = tf.keras.models.load_model(self.model_path, compile=False)
        self._set_latent_model()
                                     
    def _generator(self, x, y1, y2, shuffle):
        n = len(x)
        while True:
            indexes = np.arange(n)
            if shuffle:
                np.random.shuffle(indexes)
            for i in range(0, n, self.batch_size):
                start_index = i
                end_index = i + self.batch_size
                batch_indexes = indexes[start_index:end_index]
                x_batch = x[batch_indexes]
                y1_batch = y1[batch_indexes]
                y2_batch = y2[batch_indexes]
                yield x_batch, (y1_batch, y2_batch)
                
    def set_datasets(self):
        
        train_positions, train_values = self._load_data_files()
        
        if self.perc_test is not None:
            train_positions, test_positions, train_values, test_values = train_test_split(train_positions, train_values, 
                                                                                          test_size=self.perc_test)
        else:
            test_positions = None
            test_values = None
       
        self.n_position = train_positions.shape[1]
        self.n_value = train_values.shape[1]
           
        train_x = train_positions
        train_y1 = train_values
        train_y2 = train_positions.copy()
        
        train_generator = self._generator(train_x, train_y1, train_y2, shuffle=True)
        
        output_signature = (
            tf.TensorSpec(shape=(None, self.n_position), dtype=tf.float32),
            (tf.TensorSpec(shape=(None, self.n_value), dtype=tf.float32),
             tf.TensorSpec(shape=(None, self.n_position), dtype=tf.float32))
            )
        
        self.dataset_train = tf.data.Dataset.from_generator(
            lambda: train_generator,
            output_signature= output_signature
            )
       
        self.steps_per_epoch_train = len(train_x) // self.batch_size
               
        if test_positions is not None:
            test_x = test_positions
            test_y1 = test_values
            test_y2 = test_positions.copy()
            
            test_generator = self._generator(test_x, test_y1, test_y2, shuffle=False)
            
            self.dataset_test = tf.data.Dataset.from_generator(
                lambda: test_generator,
                output_signature=output_signature
                )
            
            self.steps_per_epoch_test = len(test_x) // self.batch_size
            
    def train(self):
        
       self._set_model() 
           
       loss_funcs = {'output_values': categorical_crossentropy, 
                     'output_positions': binary_crossentropy, 
                     }
       
       loss_weights = {'output_values': self.weights[0], 
                       'output_positions': self.weights[1], 
                       }
    
       optimizer = Adam(learning_rate=self.learning_rate)
    
       self.model.compile(optimizer=optimizer, loss=loss_funcs, loss_weights=loss_weights)
    
       learning_rate_scheduler = LearningRateScheduler(self._scheduler, verbose=0)
    
       if self.perc_test is not None:
           
             value_baseline_loss = self._compute_baseline_loss(tf.keras.losses.categorical_crossentropy, 0)
             print('value baseline loss: {}'.format(value_baseline_loss))

             position_baseline_loss = self._compute_baseline_loss(tf.keras.losses.binary_crossentropy, 1)
             print('position baseline loss: {}'.format(position_baseline_loss))

       self.model.fit(self.dataset_train, 
                     epochs=self.epochs, 
                     batch_size=self.batch_size,
                     validation_data=self.dataset_test,
                     callbacks=[learning_rate_scheduler],
                     steps_per_epoch=self.steps_per_epoch_train,
                     validation_steps=self.steps_per_epoch_test,
                     )
       
       self._set_latent_model()
    
    def _compute_baseline_loss(self, loss_func, target_index):
        total_loss = 0.0
        n = 0
        steps = 0
        for batch in self.dataset_test:
            _, train_y = batch
            target = train_y[target_index]
            batch_loss = loss_func(target, target)     
            total_loss += tf.reduce_sum(batch_loss)
            n += target.shape[0]
            if steps >= self.steps_per_epoch_test:
                break
            steps+=1
        mean_loss = total_loss / tf.cast(n, total_loss.dtype)
        return mean_loss.numpy()
                
    def pred(self, positions, model_type):
        x = Latent.get_inputs(positions)
        if model_type=='latent':
            preds = self.latent_model.predict(x)
        elif model_type=='final':
            preds = self.model.predict(x)
        else:
            raise Exception('model method is not valid')
        return preds
                
    def save(self):
        self.model.save(self.model_path)
        tf.keras.backend.clear_session()
        
    def _set_latent_model(self):
        self.latent_model = Model(inputs=self.model.input, outputs=self.model.get_layer('latent').output)

    def _scheduler(self, epoch): 
        if epoch <= int(self.epochs*0.75):
            scale = 1
        else:
            scale = 1/10
        return self.learning_rate * scale
        
    def _load_data_files(self):
        positions = None
        values = None
        filenames = os.listdir(glb.latent_training_dir)
        first = True
        for filename in filenames:
            print('loading {}'.format(filename))
            path = os.path.join(glb.latent_training_dir, filename)
            with open(path, 'rb') as f:
                chunk = pickle.load(f)
                if first:
                    positions = np.array(chunk['positions'])
                    values = np.array(chunk['values'])
                else:
                    positions = np.concatenate((positions, np.array(chunk['positions'])), axis=0)
                    values = np.concatenate((values, np.array(chunk['values'])), axis=0)  
                first=False
        return positions, values      
        
    def _set_model(self):
         input_positions = layers.Input(shape=self.n_position, name='input_positions')
         a = layers.Dense(64, activation='relu', name='latent')(input_positions)
         output_values = layers.Dense(self.n_value, activation='softmax', name='output_values')(a)
         output_positions = layers.Dense(self.n_position, activation='sigmoid', name='output_positions')(a)
         self.model = Model(inputs=input_positions, outputs=[output_values, output_positions])