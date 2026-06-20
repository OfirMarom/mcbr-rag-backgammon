import glb
import os
from utils import funcs
from game.position import Position
from game.player import Player
from game.roll import Roll
from game.move import Move
from sklearn.metrics.pairwise import cosine_similarity

class ContextBuilder():
    
    def __init__(self, latent_nn_index, only_labelled=False):
        self.latent_nn_index = latent_nn_index
        self.d_case = None
        self.d_cosine_sim = None
        self.sims = None
        self._load_cases(only_labelled)
    
    def _load_cases(self, only_labelled):
        self.d_case = {}
        filenames = os.listdir(glb.cases_dir)
        for i, filename in enumerate(filenames):   
            case_id, _ = os.path.splitext(filename)
            path = os.path.join(glb.cases_dir, filename)
            _case = funcs.open_json(path) 
            if 'latents' not in _case:
                continue
            if only_labelled and 'label' not in _case:
                continue
            if 'is_test' in _case:
                continue
            self.d_case[case_id] = _case 
           
    def set_new_case(self, new_case):
        self.new_case = new_case
        
        
    def _set_cosine_sims(self):
        self.d_cosine_sim = { 'before': None, 'after': None}
        player = Player(self.new_case['player'])
        player_key = str(player.player)
        new_latents = self.new_case['latents'][self.latent_nn_index][player_key]
        for k in self.d_cosine_sim:
            new_latent = new_latents[k]
            latents = [_case['latents'][self.latent_nn_index][player_key][k] for _, _case in self.d_case.items()] 
            cosine_sims = cosine_similarity([new_latent], latents)
            self.d_cosine_sim[k] = cosine_sims
                        
    def _set_sims(self):
        self.sims = []
        self._set_cosine_sims()
        for i, case_id in enumerate(self.d_case):
            sim_score = (self.d_cosine_sim['before'][0][i] + self.d_cosine_sim['after'][0][i])/2
            self.sims.append({
                              'case_id': case_id,
                              'score': sim_score,
                              'case_index': i
                              })
                
        self.sims = sorted(self.sims, key=lambda m: -m['score'])
    
    
    def _is_case_analysis_same(self, _case):
        return _case['img_filename'] == self.new_case['img_filename']
    
    
    def get_contexts(self, top_k):
        contexts = []
        self._set_sims()
        count = 0
        for sim in self.sims:
            if count == top_k:
                break
            case_id = sim['case_id']
            _case = self.d_case[case_id]
            if self._is_case_analysis_same(_case):
                continue
            position_before = Position(gnubg_id=_case['gnubg_id_before'])
            position_after = Position(gnubg_id=_case['gnubg_id_after'])
            context = { 'player': Player(_case['player']),
                        'roll': Roll(text=_case['roll']),
                        'move': Move(text=_case['move']),
                        'position_before': position_before,
                        'position_after': position_after,
                        'analysis': _case['analysis'],
                        'label': None if 'label' not in _case else _case['label']
                      }
            context.update(sim)
            contexts.append(context)
            count+=1
        return contexts

    def _find_case_id_index(self, case_id):
        case_ids = list(self.d_case.keys())
        return case_ids.index(case_id)

        