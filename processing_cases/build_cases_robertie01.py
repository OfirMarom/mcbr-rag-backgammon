import re
from processing_cases.build_cases import BuildCases
from game.player import Player
from game.roll import Roll

class BuildCasesRobertie01(BuildCases):
    
    def __init__(self):
        super().__init__('robertie01.pdf')
        self.problem_pattern = r'^p?roblem\.? ([l\d](?:\s?[l\d])*)[:;]'
        self.caption_pattern = self.problem_pattern + r' (?:[\w\s]*,\s)?(b[li]ack|white) to play ([l\d]\s?[l\d]).$'
        self.caption_image_max_dist = 25
        self.invert_block_rects=True
        
        
    def _blocks_to_text(self, page_index, min_y, max_y): 
       return      
        
    def _player_parser(self, text):
        return Player(0) if text.lower() == 'white' else Player(1)
                
    def _roll_parser(self, text):
        text = text.replace('l','1')
        text = text[0] + '-' + text[-1]
        return Roll(text=text)
    
    def _position_id_parser(self, text):
        return int(text.replace(' ','').replace('l','1'))

    def _find_img_caption_block(self, page_index, img_bounding_box):
        caption_blocks = self._get_caption_blocks(page_index) 
        img_lower = img_bounding_box[3]
        for caption_block in caption_blocks:
            caption_upper = caption_block['rect'][1]
            dist = img_lower - caption_upper
            if dist < self.caption_image_max_dist:
                return caption_block
        return None  
    
    def _find_analysis(self, position_id, img_page_index,  bounding_box):
        n_pages = self.source.page_count
        next_page = False
        for page_index in range(img_page_index+1, n_pages):
            problem_blocks = self._get_problem_blocks(page_index)
            for i, problem_block in enumerate(problem_blocks):
                if problem_block['position_id'] == position_id:
                    block_index = problem_block['block_index']
                    next_block_index = None if i == len(problem_blocks)-1 else problem_blocks[i+1]['block_index']
                    if next_block_index is None and page_index < n_pages-1:
                        next_page = True               
                        next_problem_blocks = self._get_problem_blocks(page_index+1)
                        next_block_index = next_problem_blocks[0]['block_index'] if len(next_problem_blocks)>0 else None
                    analysis = self._append_text_between_blocks(page_index, block_index, next_block_index, next_page)
                    return analysis
        return None 
    
    def _get_problem_blocks(self, page_index):
        blocks = self._get_blocks(page_index)
        problem_blocks = []
        for i, block in enumerate(blocks):
            rect = block[0]
            text = block[1].lower()
            matches = re.finditer(self.problem_pattern, text)
            for _match in matches:
                text = _match.group(0)
                position_id = self._position_id_parser(_match.group(1))
                d = { 
                     'rect': rect, 
                     'text': text, 
                     'position_id': position_id, 
                     'block_index': i,
                     }
                problem_blocks.append(d)
        return problem_blocks      
                
    def _append_text_between_blocks(self, page_index, block_index, next_block_index, next_page):    
        texts = []   
        blocks = self._get_blocks(page_index)
        for i, block in enumerate(blocks):
            if i > block_index:
                if not next_page and next_block_index is not None and i >= next_block_index:
                    break
                if i == len(blocks)-1:
                    continue
                text = block[1]
                texts.append(text)            
        if next_page and next_block_index is not None:
            next_blocks = self._get_blocks(page_index+1)
            for i, block in enumerate(next_blocks):
                if i >= next_block_index:
                    break 
                if i == 0:
                    continue
                text = block[1]
                texts.append(text)
                      
        text = ''.join(texts).replace('\n',' ').strip()   
        return text