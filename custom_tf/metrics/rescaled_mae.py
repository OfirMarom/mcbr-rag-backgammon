import tensorflow as tf

class RescaledMAE(tf.keras.metrics.MeanAbsoluteError):
    def __init__(self, scale=1, name='rescaled_mae', **kwargs):
        super(RescaledMAE, self).__init__(name=name, **kwargs)
        self.scale = scale
        self.mae = self.add_weight(name='mae', initializer='zeros')

    def update_state(self, y_true, y_pred, sample_weight=None):
        y_true = tf.multiply(y_true, self.scale)
        y_pred = tf.multiply(y_pred, self.scale)
        super(RescaledMAE, self).update_state(y_true, y_pred, sample_weight)

    def result(self):
        return super(RescaledMAE, self).result()
    
    def reset_state(self):
        super(RescaledMAE, self).reset_state()
      