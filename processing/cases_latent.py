import glb
import os
from utils import funcs
from game.position import Position
from game.player import Player
from game.move import Move
from processing.latent import Latent

class CasesLatent(Latent):
    
    def __init__(self, source_filename, latent_nn):
        self.source_filename  = source_filename
        self.latent_nn = latent_nn
        self.d_case = None
        self.positions_before_player0 = None
        self.positions_before_player1 = None
        self.positions_after_player0 = None
        self.positions_after_player1 = None
   
    def update(self):
        self._load_cases()
        self._set_positions()
        self._set_latents()
                                       
    def _load_cases(self):
        self.d_case = {}
        filenames = os.listdir(glb.cases_dir)
        for filename in filenames:   
            case_id, _ = os.path.splitext(filename)
            path = os.path.join(glb.cases_dir, filename)
            _case = funcs.open_json(path)
            if _case['source_filename'] != self.source_filename:
                continue
            if 'gnubg_id_before' not in _case:
                continue
            self.d_case[case_id] = _case 
            
    def _set_positions(self):
        self.positions_before_player0 = []
        self.positions_before_player1 = []
        self.positions_after_player0 = []
        self.positions_after_player1 = []
        for case_id, _case in self.d_case.items():
            
            position_before = Position(gnubg_id=_case['gnubg_id_before'])
            position_after = Position(gnubg_id=_case['gnubg_id_before'])
            
            player = Player(player=_case['player'])
            move = Move(text=_case['move'])
            
            success = move.apply(player, position_after, forward=True, reverse_move=False)
            
            if not success:
                print('could not apply move for case {}'.format(case_id))
                continue
            
            _case['gnubg_id_after'] = position_after.to_gnubg_id()
           
            position_before_swapped = Position(gnubg_id=_case['gnubg_id_before'])
            position_before_swapped.swap_players()
            position_after_swapped = Position(gnubg_id=_case['gnubg_id_after'])
            position_after_swapped.swap_players()
            
            if player == 1:
                self.positions_before_player1.append(position_before)
                self.positions_before_player0.append(position_before_swapped)
                self.positions_after_player1.append(position_after)
                self.positions_after_player0.append(position_after_swapped)
            else:
                self.positions_before_player0.append(position_before)
                self.positions_before_player1.append(position_before_swapped)
                self.positions_after_player0.append(position_after)
                self.positions_after_player1.append(position_after_swapped)
            
        
    
    def _set_latents(self):
        if self.latent_nn is not None:
            latents_before_player0 = self.latent_nn.pred(self.positions_before_player0, model_type='latent') 
            latents_before_player1 = self.latent_nn.pred(self.positions_before_player1, model_type='latent')
            latents_after_player0 = self.latent_nn.pred(self.positions_after_player0, model_type='latent') 
            latents_after_player1 = self.latent_nn.pred(self.positions_after_player1, model_type='latent')
        else:
            latents_before_player0 = Latent.get_inputs(self.positions_before_player0) 
            latents_before_player1 = Latent.get_inputs(self.positions_before_player1)
            latents_after_player0 =  Latent.get_inputs(self.positions_after_player0) 
            latents_after_player1 = Latent.get_inputs(self.positions_after_player1) 
            
        count = 0
        for case_id, _case in self.d_case.items():
            
            _case = self.d_case[case_id]
            
            if 'gnubg_id_after' not in _case:
                continue
            
            latents = {}
            for player in [0, 1]:
                if player == 0:         
                    latents_before_player = latents_before_player0  
                    latents_after_player = latents_after_player0                    
                else:
                    latents_before_player = latents_before_player1
                    latents_after_player = latents_after_player1
         
                latents[player] = {}
                latents[player]['before'] =latents_before_player[count].tolist()
                latents[player]['after'] = latents_after_player[count].tolist()
            
            if 'latents' not in _case:
                _case['latents'] = []
                
            _case['latents'].append(latents)
            count+=1
            
    def save(self):
        for case_id, _case in self.d_case.items():
            filename = case_id + '.json'
            path = os.path.join(glb.cases_dir, filename)
            funcs.save_json(_case, path)
                 
            
