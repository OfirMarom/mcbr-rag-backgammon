import glb
from processing.latent_nn import LatentNN
import tensorflow as tf
import gc

y_true = [[0, 1, 0], [0, 0, 1]]
y_pred = [[0.05, 0.95, 0], [0.1, 0.8, 0.1]]
loss = tf.keras.losses.categorical_crossentropy(y_true, y_pred)

for weights in glb.latent_weights:
    if weights is None:
        continue
    gc.collect()
    latent_nn = LatentNN(weights, perc_test=None)
    latent_nn.set_datasets()
    latent_nn.train()
    latent_nn.save()
    