import glb
from abc import ABC, abstractmethod
import numpy as np

class Latent(ABC):
       
   def get_inputs(positions):
       inputs = []
       for position in positions:
           _input = Latent.get_input(position)
           inputs.append(_input)
       x = np.array(inputs)
       return x
       
   def get_input(position):
        
        _input = [None] * glb.position_encoding_size
       
        off0 = position.get_off(0)
        _input[0] = off0 / float(15)
        
        off1 = position.get_off(1)
        _input[1] = off1 / float(15)
    
        index = 2
        
        bar0 = position.get_bar(0)
        _input[index:index + 4] = Latent.point_to_vect(bar0)
        index += 4
        
        for i in range(1, 25):
            point = position.get_point(i)
            if point.is_occupied(0):
                _input[index:index + 4] = Latent.point_to_vect(point)
            else:
                _input[index:index + 4] = Latent.point_to_vect(None)
            index += 4
    
        bar1 = position.get_bar(1)
        _input[index:index + 4] = Latent.point_to_vect(bar1)
        index += 4
        
        for i in range(1, 25):
            point = position.get_point(i)
            if point.is_occupied(1):
                _input[index:index + 4] = Latent.point_to_vect(point)
            else:
                _input[index:index + 4] = Latent.point_to_vect(None)
            index += 4
         
        return _input    
          
       
   def point_to_vect(point):
       if point is None:
           return [0.0, 0.0, 0.0, 0.0]
       if point.num==1:
           return [1.0, 0.0, 0.0, 0.0]
       elif point.num==2:
           return [0.0, 1.0, 0.0, 0.0]
       elif point.num>2:
           return [0.0, 0.0, 1.0, (point.num-3)/12.0]
       else:
           return [0.0, 0.0, 0.0, 0.0]