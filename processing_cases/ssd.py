import glb
import os
import tensorflow as tf
import ssd.utils.train_utils as train_utils
import ssd.utils.data_utils as data_utils
import ssd.utils.bbox_utils as bbox_utils
import ssd.utils.drawing_utils as drawing_utils
from ssd.custom_loss import CustomLoss
from ssd.custom_metric import CustomMetric
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import ModelCheckpoint
from ssd.models.decoder import get_decoder_model
from utils import funcs
from tensorflow.keras.callbacks import LearningRateScheduler

class SSD():
    
    def __init__(self, load_model=False):
       funcs.set_gpu(set_tf_gpu_allocator=False)
       self.hyper_params = train_utils.get_hyper_params(glb.ssd_backbone)
       self.labels = ['bkg', 'brd']
       self.hyper_params['total_labels'] = len(self.labels)
       self.batch_size = 64
       self.epochs = 10
       self.learning_rate = 0.0001
       self.weights_path = os.path.join(glb.model_dir, 'page_weights.h5')
       self.prior_boxes = bbox_utils.generate_prior_boxes(self.hyper_params['feature_map_shapes'], self.hyper_params['aspect_ratios'])
       self._set_model()
       if load_model:
           self.model.load_weights(self.weights_path)
         
    def _set_model(self):
       if glb.ssd_backbone == 'mobilenet_v2_160':
            from ssd.models.mobilenet_v2_160 import get_model, init_model
       elif glb.ssd_backbone == 'mobilenet_v2_300':
           from ssd.models.mobilenet_v2_300 import get_model, init_model
       elif glb.ssd_backbone == 'vgg16_300':
           from ssd.models.vgg16_300 import get_model, init_model
       else:
           raise Exception('backbone not supported')
       model = get_model(self.hyper_params)
       init_model(model, self.hyper_params)
       self.model = model
       
    def _get_test_data(self, image_dir):
        img_size = self.hyper_params['img_size']
        test_data = data_utils.get_test_dataset(img_size, image_dir = image_dir)
        total_items = tf.data.experimental.cardinality(test_data).numpy()
        image_paths = test_data.map(lambda x: x['image'][0])
        image_paths = [p.numpy().decode('utf-8') for p in image_paths]
        image_filenames = [os.path.split(p)[-1] for p in image_paths]
        test_data = test_data.map(lambda x : data_utils.preprocessing(x, img_size, img_size))
        data_shapes = data_utils.get_data_shapes()
        padding_values = data_utils.get_padding_values()
        test_data = test_data.padded_batch(self.batch_size, padded_shapes=data_shapes, padding_values=padding_values)
        return test_data, total_items, image_filenames 
        
      
    def _get_training_data(self):
        img_size = self.hyper_params['img_size']
        train_data, val_data = data_utils.get_train_val_datasets(img_size, image_dir = glb.page_images_dir , json_dir = glb.page_data_dir)

        train_total_items = tf.data.experimental.cardinality(train_data).numpy()
        val_total_items = tf.data.experimental.cardinality(val_data).numpy()
           
        train_data = train_data.map(lambda x : data_utils.preprocessing(x, img_size, img_size))
        val_data = val_data.map(lambda x : data_utils.preprocessing(x, img_size, img_size))
        
        data_shapes = data_utils.get_data_shapes()
        padding_values = data_utils.get_padding_values()

        train_data = train_data.shuffle(self.batch_size*4).padded_batch(self.batch_size, padded_shapes=data_shapes, padding_values=padding_values)
        val_data = val_data.padded_batch(self.batch_size, padded_shapes=data_shapes, padding_values=padding_values)
        
        ssd_train_feed = train_utils.generator(train_data, self.prior_boxes, self.hyper_params)
        ssd_val_feed = train_utils.generator(val_data, self.prior_boxes, self.hyper_params)
        
        return ssd_train_feed, ssd_val_feed, train_total_items, val_total_items
    
    
    def _scheduler(self, epoch): 
        if epoch < 5:
            scale = 1
        else:
            scale= 1/10
        return self.learning_rate * scale  
    
    def train(self):
        
        ssd_train_feed, ssd_val_feed, train_total_items, val_total_items = self._get_training_data()
      
        model = self.model
        
        loss = CustomLoss(self.hyper_params['neg_pos_ratio'], self.hyper_params['loc_loss_alpha'])
        metric = CustomMetric()

        model.compile(optimizer=Adam(learning_rate=self.learning_rate),
                      loss=[loss.loc_loss_fn, loss.conf_loss_fn],
                      metrics = [metric])
        
        checkpoint_callback = ModelCheckpoint(self.weights_path, monitor='val_loss', save_best_only=True, save_weights_only=True)
        learning_rate_scheduler = LearningRateScheduler(self._scheduler, verbose=0)

        step_size_train = train_utils.get_step_size(train_total_items, self.batch_size)
        step_size_val = train_utils.get_step_size(val_total_items, self.batch_size)

        model.fit(ssd_train_feed,
                  steps_per_epoch=step_size_train,
                  validation_data=ssd_val_feed,
                  validation_steps=step_size_val,
                  epochs=self.epochs,
                  callbacks=[checkpoint_callback, learning_rate_scheduler])
    
    def pred(self, image_dir, draw_predictions=False):
        test_data, total_items, image_filenames = self._get_test_data(image_dir)
        decoder_model = get_decoder_model(self.model, self.prior_boxes, self.hyper_params)
        step_size = train_utils.get_step_size(total_items, self.batch_size)
        pred_bboxes, pred_labels, pred_scores = decoder_model.predict(test_data, steps=step_size, verbose=1)
        
        if draw_predictions:
            drawing_utils.draw_predictions(test_data, pred_bboxes, pred_labels, pred_scores, self.labels, self.batch_size)

        img_size = self.hyper_params['img_size']
        pred_bboxes = bbox_utils.denormalize_bboxes(pred_bboxes, img_size, img_size)  
        
        pred_bboxes = pred_bboxes.numpy()
        
        d = {}
        
        for idx, image_filename in enumerate(image_filenames):
            d[image_filename] = pred_bboxes[idx]
            
        return d    
        
        