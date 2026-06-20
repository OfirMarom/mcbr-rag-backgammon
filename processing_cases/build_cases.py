import glb
import os
import fitz
from abc import ABC, abstractmethod
import re
from game.move_step import MoveStep
from game.move import Move
from utils import funcs

class BuildCases(ABC):
    
    def __init__(self, source_filename):
        self.source_filename = source_filename
        source_path = os.path.join(glb.sources_dir, self.source_filename)
        self.source = fitz.open(source_path)
        self.move_steps_max_dist = 100
        self.caption_pattern = None
        self.page_bounding_boxes = None
        self.invert_block_rects = None
            
    def dispose(self):
       self.source.close()
        
    @abstractmethod
    def _player_parser(self, text):
        pass

    @abstractmethod
    def _roll_parser(self, text):
        pass
    
    @abstractmethod
    def _position_id_parser(self, text):
        pass
    
    @abstractmethod
    def _find_img_caption_block(self, page_index, img_bounding_box):
        pass
  
    @abstractmethod
    def _find_analysis(self, position_id, page_index, bounding_box):
        pass
    
    @abstractmethod
    def _blocks_to_text(self, page_index, min_y, max_y): 
       pass     
      
    def _load_page_bounding_boxes(self):
        self.page_bounding_boxes = {}
        filenames = os.listdir(glb.indexed_board_data_dir)
        for filename in filenames:
            json_path = os.path.join(glb.indexed_board_data_dir, filename)
            data = funcs.open_json(json_path)
            if data['source_filename'] != self.source_filename:
                continue
            page_index = data['page_index']
            bounding_box = data['bounding_box']
            if page_index not in self.page_bounding_boxes:
                self.page_bounding_boxes[page_index] = []
            self.page_bounding_boxes[page_index].append(bounding_box)    
            
    def _get_blocks(self, page_index):
        page = self.source.load_page(page_index) 
        blocks = page.get_text('blocks')
        blocks_new = []
        for block in blocks:
            text = block[4]
            if self.invert_block_rects:
                rect = [block[1], 
                        page.rect[3] - block[2],
                        block[3],
                        page.rect[3] - block[0]]
            else:
                rect = list(block[0:4])
            blocks_new.append((rect, text))
        return blocks_new 
    
                    
    def _get_caption_blocks(self, page_index):
        caption_blocks = []
        blocks = self._get_blocks(page_index)
        for i, block in enumerate(blocks):
            text = block[1]
            text = text.lower()
            _match = re.search(self.caption_pattern, text)
            if not _match:
                continue
            position_id = self._position_id_parser(_match.group(1))
            player = self._player_parser(_match.group(2))
            roll = self._roll_parser(_match.group(3))
            d = { 
                 'rect': block[0], 
                 'position_id': position_id, 
                 'block_index': i,
                 'player': player,
                 'roll': roll
                 }
            caption_blocks.append(d)
        return caption_blocks
    
    def _find_closest_bounding_box_below(self, page_index, bounding_box):
        if page_index not in self.page_bounding_boxes:
            return None
        bounding_boxes = self.page_bounding_boxes[page_index]
        closest_bounding_box = None           
        for bb in bounding_boxes:
            if bb[1] > bounding_box[3]:
                if closest_bounding_box == None or bb[1] > closest_bounding_box[1]:
                   closest_bounding_box = bb
        return closest_bounding_box 

    def _find_top_bounding_box(self, page_index):        
        if page_index not in self.page_bounding_boxes:
            return None
        bounding_boxes = self.page_bounding_boxes[page_index]
        first_bounding_box =  min(bounding_boxes, key=lambda bb: bb[1])
        return first_bounding_box                          
    
    def _find_analysis_below_bounding_box(self, problem_id, page_index, bounding_box):
        analysis = None
        closest_bounding_box = self._find_closest_bounding_box_below(page_index, bounding_box)
        if closest_bounding_box is None and page_index < self.source.page_count-1:
            next_page_top_bounding_box = self._find_top_bounding_box(page_index+1)
        if closest_bounding_box is not None:    
            analysis = self._blocks_to_text(page_index, min_y=bounding_box[3], max_y=closest_bounding_box[1]) 
        elif closest_bounding_box is None and next_page_top_bounding_box is not None:
            analysis = self._blocks_to_text(page_index, min_y=bounding_box[3], max_y=None)
            analysis += ' ' + self._blocks_to_text(page_index+1, min_y=None, max_y=next_page_top_bounding_box[1])
        if analysis is None or len(analysis) <= 50:
            return None
        return analysis
                                 
    def _extract_moves(self, player, roll, text):
        move_step_pattern = r'(2[0-4]|1[0-9]|[1-9]|bar)(/(2[0-4]|1[0-9]|[1-9])(\*?)){0,2}(/(2[0-4]|1[0-9]|[1-9]|off)\*?(\([2-4]\))?)'
        text = text.lower()
        moves = set()
        matches = list(re.finditer(move_step_pattern, text))
        for i in range(0, len(matches)):
            move_steps = []
            move_steps_start_index = None
            for j in range(i, len(matches)): 
                _match = matches[j]
                start_index = _match.start()
                
                if len(move_steps)==0:
                    move_steps_start_index = start_index
            
                move_steps +=  MoveStep.list_from_text(_match.group(0))
                
                if start_index - move_steps_start_index > self.move_steps_max_dist:
                    move_steps = []
                    continue
                
                move = Move(move_steps=move_steps)
                
                success = roll.match_to_move(player, move)
                if success:
                  moves.add(move)
                  move_steps = []
                     
        return sorted(list(moves))

    def build_cases(self):
        filenames = os.listdir(glb.indexed_board_data_dir)
        for filename in filenames:
            print(filename)
            base_filename, _ = os.path.splitext(filename)
            img_filename = base_filename + '.png'
            json_path = os.path.join(glb.indexed_board_data_dir, filename)
            data = funcs.open_json(json_path)
            if data['source_filename'] != self.source_filename:
                continue
            page_index = data['page_index']
            bounding_box = data['bounding_box']
            caption_block = self._find_img_caption_block(page_index, bounding_box)
            if caption_block is None:
                continue
            position_id = caption_block['position_id']
            player = caption_block['player']
            roll = caption_block['roll']
            analysis = self._find_analysis(position_id, page_index, bounding_box)
            if analysis is None:
                continue
            moves = self._extract_moves(player, roll, analysis)
            for move in moves:
                _case = {
                        'source_filename': self.source_filename,
                        'img_page_index': page_index,
                        'position_id': position_id,
                        'img_filename': img_filename,
                        'analysis': analysis,
                        'player': player.player,
                        'roll': str(roll),
                        'move': str(move)
                        }  
                self._save(_case)
                 
    def _save(self, _case):
        index_id = funcs.get_uuid(self.__class__.__name__) 
        save_path = os.path.join(glb.cases_dir, index_id + '.json')
        funcs.save_json(_case, save_path)