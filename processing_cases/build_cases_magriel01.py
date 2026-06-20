import re
from processing_cases.build_cases import BuildCases
from game.player import Player
from game.roll import Roll

class BuildCasesMagriel01(BuildCases):
    
    def __init__(self):
        super().__init__('magriel01.pdf')
        self.caption_image_max_dist = 100
        self.position_pattern = r'(roll|position) \d+[abcd]?\b'
        self.caption_pattern = r'^((?:roll|position) \d+[abcd]?)(?:\s+for [ox]\s+)?\s+([ox]) to play (\d(?:-\d)?)\s*'
        self._load_page_bounding_boxes()
        self.invert_block_rects=False
                    
    def _player_parser(self, text):
        return Player(0) if text.lower() == 'o' else Player(1)
                
    def _roll_parser(self, text):
        return Roll(text=text)        
    
    def _position_id_parser(self, text):
        return text
    
    def _find_img_caption_block(self, page_index, img_bounding_box):
        caption_blocks = self._get_caption_blocks(page_index)
        for caption_block in caption_blocks:
            caption_rect = caption_block['rect']
            if caption_rect[1] < img_bounding_box[1] or caption_rect[3] > img_bounding_box[3]:
                continue
            if img_bounding_box[0] - caption_rect[2] > self.caption_image_max_dist:
                continue
            return caption_block
        return None 
    
    def _find_analysis(self, position_id, page_index, bounding_box):
        if position_id.startswith('position'):
            return self._find_analysis_for_position(position_id, page_index)
        elif position_id.startswith('roll'):
            return self._find_analysis_below_bounding_box(position_id, page_index, bounding_box)
          
    def _find_analysis_for_position(self, position_id, page_index):
        page_indexes = []
        if page_index > 0:
            page_indexes.append(page_index-1)
        page_indexes.append(page_index)
        if page_index < self.source.page_count-1:
            page_indexes.append(page_index+1)
        analysis = ''
        n_chars = 1000
        for page_index in page_indexes:
            text = self._blocks_to_text(page_index)   
            matches = list(re.finditer(self.position_pattern, text, re.IGNORECASE))
            for i, _match in enumerate(matches):
                if _match.group(0).lower() != position_id:
                    continue
                start = _match.start()
                if i < len(matches)-1:
                    end = matches[i+1].start()
                else:
                    end = min(_match.end() + n_chars, len(text))     
                analysis += text[start: end] + '\n'
        if len(analysis)==0:
            return None
        return analysis
    
    def _blocks_to_text(self, page_index, min_y=None, max_y=None):        
        blocks = self._get_blocks(page_index)
        caption_blocks = self._get_caption_blocks(page_index)
        text = ''
        for i, block in enumerate(blocks):
            if i==0:
                continue
            if any(caption_block['block_index']==i for caption_block in caption_blocks):
                continue
            block_rect = block[0]
            if min_y is not None and block_rect[1] <= min_y:
                continue
            if max_y is not None and block_rect[3] >= max_y:
                continue
            text+=block[1]
        text = text.replace('\n', ' ')    
        text = re.sub(r'\s*24?\s*23\s*22\s*21\s*20\s*19?\s*',' ', text)
        text = re.sub(r'\s*18?\s*17\s*16\s*15\s*14\s*13?\s*', ' ', text)  
        text = re.sub(r'\s*1?\s*2\s*3\s*4\s*5\s*6?\s*', ' ', text)  
        text = re.sub(r'\s*7?\s*8\s*9\s*10\s*11\s*12?\s*', ' ', text) 
        text = text.strip()
        return text
    
    