import re
from processing_cases.build_cases import BuildCases
from game.player import Player
from game.roll import Roll

class BuildCasesTrice01(BuildCases):
    
    def __init__(self):
        super().__init__('trice01.pdf')
        self.caption_image_max_dist = 175
        self.player_roll_pattern = r'(b?l[ao]ck|white)\s*to\s*play\s*(\d\d)$'
        self.caption_pattern = r'position (\d-\d\d?)\*?$'
        self._load_page_bounding_boxes()
        self.invert_block_rects= True
    
    def _player_parser(self, text):
        return Player(0) if text.lower() == 'white' else Player(1)

    def _roll_parser(self, text):
        text = text[0] + '-' + text[-1]
        return Roll(text=text)
    
    def _position_id_parser(self, text):
        return text
    
    def _find_analysis(self, position_id, page_index, bounding_box):
        return self._find_analysis_below_bounding_box(position_id, page_index, bounding_box)
    
    def _blocks_to_text(self, page_index, min_y=None, max_y=None):        
        blocks = self._get_blocks(page_index)
        caption_blocks = self._get_caption_blocks(page_index)
        text = ''
        for i, block in enumerate(blocks):
            if i ==len(blocks)-1:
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
        text = re.sub(r'[l1]. 2. 3..*\d\d\d\)',' ', text)
        text = text.strip()
        return text
    
                
    def _find_player_roll_below_block(self, page_index, block):
        blocks = self._get_blocks(page_index)
        for b in blocks:
            if b[0][1] < block[0][3]:
                continue
            text = b[1].lower()
            _match = re.search(self.player_roll_pattern, text)
            if not _match:
                continue
            player = self._player_parser(_match.group(1))
            roll = self._roll_parser(_match.group(2))
            return player, roll
        return None
    
    def _get_caption_blocks(self, page_index):
        caption_blocks = []
        blocks = self._get_blocks(page_index)
        for i, block in enumerate(blocks):
            text = block[1].lower()
            _match = re.search(self.caption_pattern, text)
            if not _match:
                continue
            player_roll_below = self._find_player_roll_below_block(page_index, block)
            if player_roll_below is None:
                continue
            position_id = self._position_id_parser(_match.group(1))
            player, roll = player_roll_below
            d = { 
                 'rect': block[0], 
                 'position_id': position_id, 
                 'block_index': i,
                 'player': player,
                 'roll': roll
                 }
            caption_blocks.append(d)
        return caption_blocks
     
    def _find_img_caption_block(self, page_index, img_bounding_box):
        caption_blocks = self._get_caption_blocks(page_index) 
        img_right = img_bounding_box[2]
        for caption_block in caption_blocks:
            caption_rect = caption_block['rect']
            if caption_rect[1] < img_bounding_box[1] or caption_rect[3] > img_bounding_box[3]:
                continue
            caption_right = caption_block['rect'][2]
            dist = caption_right - img_right  
            if dist < self.caption_image_max_dist:
                return caption_block
        return None      