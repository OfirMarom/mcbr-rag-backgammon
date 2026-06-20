import tensorflow as tf
from ssd.custom_loss import CustomLoss

class CustomMetric(tf.keras.metrics.Metric):
    def __init__(self, **kwargs):
        super(CustomMetric, self).__init__(**kwargs)
        self.loc_loss = self.add_weight(name='loc_loss', initializer='zeros')
        self.conf_loss = self.add_weight(name='conf_loss', initializer='zeros')
        self.total_loss = self.add_weight(name='total_loss', initializer='zeros')
        self.total = self.add_weight(name='total_batches', initializer='zeros')
        
    def update_state(self, y_true, y_pred, sample_weight=None):
        
         loss = CustomLoss(1, 1)
         
         batch_size = tf.cast(tf.shape(y_true)[0], tf.float32)
         is_loc = tf.cast(tf.shape(y_true)[2], tf.int32) == 4
         
         if is_loc:
             loss = loss.loc_loss_fn(y_true, y_pred)
             sum_loss = tf.reduce_sum(loss)
             self.loc_loss.assign_add(tf.reduce_sum(loss))
         else:
              loss = loss.conf_loss_fn(y_true, y_pred)
              sum_loss = tf.reduce_sum(loss)
              self.conf_loss.assign_add(sum_loss)
         
         self.total_loss.assign_add(sum_loss)       
         self.total.assign_add(batch_size)

    def result(self):
       return self.total_loss / self.total

    def reset_state(self):
        self.loc_loss.assign(0)
        self.conf_loss.assign(0)
        self.total_loss.assign(0)
        self.total.assign(0)
        