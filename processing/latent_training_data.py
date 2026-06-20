import glb
import os
from processing.latent import Latent
from game.position import Position
import pickle
from joblib import Parallel, delayed
from tqdm import tqdm
from utils.rollout_data import RolloutData


class LatentTrainingData(Latent):
    
    prob_thresh = 0.0001
   
    def apply(row):
        gnubg_id = row[0]
        probs = row[1]
        position = Position(gnubg_id=gnubg_id)
        _input = Latent.get_input(position)
        p_win_3 = probs[2]
        p_win_2 = probs[1]-p_win_3
        p_win_1 = probs[0]-p_win_2-p_win_3
        p_lose_3 = probs[4]
        p_lose_2 = probs[3]-p_lose_3
        p_lose_1 = 1-p_win_1-p_win_2-p_win_3-p_lose_2-p_lose_3
        output = [p_win_1, p_win_2, p_win_3, p_lose_1, p_lose_2, p_lose_3]
        for j in range(len(output)):
            o = output[j]
            if o < 0:
                if o < -LatentTrainingData.prob_thresh:
                    print('{} warning output has negative value {} less than thresh'.format(gnubg_id, o))
                o = 0
                output[j] = o
        sum_output = sum(output)
        if sum_output>1 + LatentTrainingData.prob_thresh or sum_output < 1-LatentTrainingData.prob_thresh:
            print('warning sum outpout noy equal to 1 for {} {}'.format(gnubg_id, sum_output))
        result = { 'gnubg_id': position.to_gnubg_id(), 'position': _input, 'value': output }
        return result 
    
    def __init__(self, parallel=True):
      self.parallel = parallel
      self.rollout_data = None
      self.chunk = None
      self.chunk_size = 250000
   
    def process(self):
        self.rollout_data = RolloutData()
        self.rollout_data.read_files()
        total = self.rollout_data.n_rows
        for i in range(0, total, self.chunk_size):
            start_index = i
            end_index = min(i + self.chunk_size, total)
            self._set_chunk(start_index, end_index)
            self._save_chunk(start_index, end_index)
        
   
    def _set_chunk(self, start_index, end_index):
        rows = self.rollout_data.get_rows(start_index, end_index)
        if self.parallel:
            results = Parallel(n_jobs=8, backend='loky')(delayed(LatentTrainingData.apply)(row) for row in tqdm(rows))
        else:
            results = [None] * len(rows)
            for i, row in enumerate(rows):
                print(i)
                results[i] = LatentTrainingData.apply(row)     
        gnubg_ids = []
        positions = []
        values = []
        for result in results:
            gnubg_ids.append(result['gnubg_id'])
            positions.append(result['position'])
            values.append(result['value']) 
        self.chunk = {
                 'gnubg_ids': gnubg_ids,
                 'positions': positions,
                 'values': values,
                 }   

    def _save_chunk(self, start_index, end_index):
        path = os.path.join(glb.latent_training_dir, 'data_{}_{}.pkl'.format(start_index, end_index))
        with open(path, 'wb') as f: 
            pickle.dump(self.chunk, f)