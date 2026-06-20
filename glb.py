from enum import Enum
import uuid

class LLMProviders(Enum):
    groq = 0
    together_ai = 1
    
test_case_seeds = [262431, 299542, 850113, 781658, 955662, 620838, 457165, 424223, 114535, 158928, 949459, 487385, 227188, 989997, 155924, 222123, 998847, 475629, 356080, 767944, 480458, 386314, 764604, 142658, 341209, 997829, 323471, 348989, 546259, 95100, 170713, 557911, 450825, 785528, 949953, 780024, 180692, 836521, 595480, 999221, 14607, 721022, 331986, 917427, 572911, 66299, 120359, 311129, 543947, 145655]
n_test_cases = 30
latent_weights = [None, (0, 1), (1, 0), (1, 1), (1, 0.1), (1, 0.01), (1, 0.001), (1, 0.0001)]
count_llm_queries = 0

model_dir = r'gitignore\models'
assets_board_dir = r'assets\boards'
rollout_dir = r'gitignore\data\rollouts'
sources_dir = r'gitignore\sources'
board_images_dir = r'gitignore\data\board-images'
landmark_images_dir = r'gitignore\data\landmark-images'
landmark_data_dir = r'gitignore\data\landmark-data'
parts_images_dir = r'gitignore\data\parts-images'
parts_data_dir = r'gitignore\data\parts-data'
page_board_images_dir = r'gitignore\data\page-board-images'
page_board_data_dir = r'gitignore\data\page-board-data'
page_images_dir = r'gitignore\data\page-images'
page_data_dir = r'gitignore\data\page-data'
indexed_board_images_dir = r'gitignore\data\indexed-board-images'
indexed_board_data_dir = r'gitignore\data\indexed-board-data'
cases_dir = r'gitignore\cases'
latent_training_dir =  r'gitignore\data\latent-training-data'
results_dir = r'results'

temp1_dir = r'gitignore\temp\temp1'
temp2_dir = r'gitignore\temp\temp2'
temp_source_images_dir = r'gitignore\temp\source-images'
cloud_dir = r'C:\Users\ofire\Google Drive\LLM Paper\mcbr-rag-bu'

unit_test_board_images_dir = r'gitignore\unit_tests\board_images'
unit_test_landmarks_dir = r'gitignore\unit_tests\landmarks'
unit_test_pages_dir = r'gitignore\unit_tests\pages'
unit_test_part_images_dir = r'gitignore\unit_tests\part_images'

experiments_prompts_responses_dir = r'gitignore\experiments\prompts_responses'

uuid_namespace = uuid.UUID('ef506409-50eb-4c3c-b9c0-6ecc9b0513dc')

ssd_backbone = 'mobilenet_v2_160'
n_jobs = 8
num_checkers_per_player = 15
image_max_checkers = 6
image_dim = 224
image_landmarks_dim = 160
max_pixel_value = 255
image_part_width = 24
image_part_height = 72
max_boards_per_page = 4
page_dim = 160
position_encoding_size = 202

class BoardPartCats(str, Enum):
    point = 'point'
    bar = 'bar'
    
board_quadrants = {
    1: [1,2,3,4,5,6],
    2: [7,8,9,10,11,12],
    3: [13,14,15,16,17,18],
    4: [19,20,21,22,23,24]
    }
    
player_symbols = {
    None: [''],
    0 : ['O'],
    1 : ['X']
  }

base16_gnubg_to_int = {
    'A': 0,
    'B': 1,
    'C': 2,
    'D': 3,
    'E': 4,
    'F': 5,
    'G': 6,
    'H': 7,
    'I': 8,
    'J': 9,
    'K': 10,
    'L': 11,
    'M': 12,
    'N': 13,
    'O': 14,
    'P': 15
}

base16_char_to_gnubg = {
        '0': 'A',
        '1': 'B', 
        '2': 'C', 
        '3': 'D',
        '4': 'E', 
        '5': 'F', 
        '6': 'G', 
        '7': 'H',
        '8': 'I', 
        '9': 'J', 
        'a': 'K', 
        'b': 'L',
        'c': 'M', 
        'd': 'N', 
        'e': 'O', 
        'f': 'P'
    }

tables_of_contents = {
    'robertie01.pdf':{
        (25, 61): ('The Opening', 'Early Game Strategy'),
        (62, 78): ('Flexibility',  'Builders and Flexibility'),
        (79, 127): 'The Middle Game',
        (128, 135): 'The 5-Point',
        (136, 157): ('The Blitz', 'Blitz Strategy'),
        (158, 165): ('One Man Back','One Man Back'),
        (166, 184): ('Holding Games', 'Backgames and Holding Games'),
        (185, 200): ('Priming Games', 'Priming Strategy'),
        (201, 207): ('Connectivity', 'Connectivity'),
        (208, 213): ('Hit or Not?', 'Hitting Decisions'),
        (214, 217): ('Breaking Anchor', 'Anchor Plays'),
        (218, 220): 'Crunch Positions',
        (221, 225): ('Action Doubles', 'Doubling Theory'),
        (226, 230): ('Late-Game Blitz','Blitz Strategy'),
        (231, 236): 'Post-Blitz Turnaround Games',
        (237, 241): ('Too Good to Double', 'Doubling Theory'),
        (242, 256): ('Ace Point Games', 'Defensive Ace Point Games'),
        (257, 279): ('Back Games', 'Backgames and Holding Games'),
        (280, 291): ('The Containment Game', 'Containment'),
        (292, 312): ('Post-Ace-Point Games', 'Containment'),
        (313, 317): ('Playing for a Gammon', 'Gammon Strategy'),
        (318, 322): ('Saving the Gammon', 'Gammon Strategy'),
        (323, 336): ('Bearing off Against Contact', 'Endgame Against Contact'),
        (337, 343): 'Various Endgames',
        (344, 351): ('The Race', 'Endgame No Contact'),
        (352, 372): ('The Bearoff', 'Endgame No Contact')
        },
    'magriel01.pdf':{
        (156, 178): ('Builders and Flexibility',  'Builders and Flexibility'),
        (179, 197): ('Duplication and Diversification', 'Duplication and Diversification'),
        (198, 209): ('When You Are Forced to Leave Shots', 'Risk and Safety'),
        (212, 217): ('Modern Opening Theory', 'Early Game Strategy'),
        (218, 229): ('Safe Play vs. Bold Play', 'Risk and Safety'),
        (230, 242): ('Slotting', 'Builders and Flexibility'),
        (243, 247): ('Action Play', 'Risk and Safety'),
        (248, 254): ('One Man Back','One Man Back'),
        (255, 265): ('Golden Point', 'Anchor Plays'),
        (266, 276): ('Splitting', 'Builders and Flexibility'),
        (277, 283): ('Doubling Theory', 'Doubling Theory'),
        (286, 300): ('No Possible Contact', 'No Possible Contact'),
        (301, 332): ('Avoiding Contact', 'Endgame Against Contact'),
        (333, 347): ('After Contact', 'Containment'),
        (350, 363): ('Priming and Blocking', 'Priming Strategy'),
        (364, 375): ('Control of the Outside', 'Containment'),
        (376, 389): ('Timing', 'Timing'),
        (390, 401): ('Holding Game and Backgame', 'Backgames and Holding Games')
        },
    'trice01.pdf':{
        (23, 27): ('Primes And The Closeout', 'Priming Strategy'),
        (28, 33): ('Blitz', 'Blitz Strategy'),
        (34, 38): ('Anchors', 'Anchor Plays'),
        (39, 43): ('The Defensive Ace Point', 'Defensive Ace Point Games'),
        (44, 49): ('High Anchors And Holding Games', 'Backgames and Holding Games'),
        (50, 55): ('The Opening Roll', 'Early Game Strategy'),
        (56, 61): ('Blots, Shots, And Odds', 'Risk and Safety'),
        (62, 66): ('To Hit Or Not To Hit?', 'Hitting Decisions'),
        (76, 80): 'Premature Burial',
        (81, 86): ('Staying Connected','Connectivity'),
        (87, 90): ('Bringing It Home', 'Endgame Against Contact'),
        (91, 95): ('Gaining Time', 'Timing'),
        (96, 99): ('Duplication', 'Duplication and Diversification'),
        (100, 104): ('Diversification', 'Duplication and Diversification'),
        (164, 216): ('Backgames', 'Backgames and Holding Games'),
        (217, 244): ('Primes', 'Priming Strategy')
        } 
    }
    


board_to_image_metadata = {
    '1' : {
        'start_x': 23,
        'start_y': 298,
        'inc_x': 30,
        'inc_y': 20,
        'bar_width': 24,
        'range_x': 3,
        'range_y': 6,
        'bar_start_x': 200,
        'bar_start_y': 170,
        'bar_range_start_y': 15,
        },
    '2' : {
        'start_x': 14,
        'start_y': 216,
        'inc_x': 27,
        'inc_y': 20,
        'bar_width': 32,
        'range_x': 3,
        'range_y': 4,
        'bar_start_x': 180,
        'bar_start_y': 118,
        'bar_range_start_y': 15,
        },
    '3': {
        'start_x': 16,
        'start_y': 275,
        'inc_x': 24,
        'inc_y': 24,
        'bar_width': 25,
        'range_x': 3,
        'range_y': 4,
        'bar_start_x': 162,
        'bar_start_y': 156,
        'bar_range_start_y': 15,
        }
    }


init_landmarks = {
    '1': {
        'center_x': 112,
        'center_y': 111,     
        'p1_left_x': 6, 
        'p6_right_x': 103,
        'p1_base_y': 202,
        'p1_peak_y': 119
        },
    '2': {
        'center_x': 112,
        'center_y': 111,     
        'p1_left_x': 1, 
        'p6_right_x': 102,
        'p1_base_y': 208,
        'p1_peak_y': 117
        },
    '3': {
        'center_x': 111,
        'center_y': 111,     
        'p1_left_x': 5, 
        'p6_right_x': 101,
        'p1_base_y': 205,
        'p1_peak_y': 119
        }
    }

init_border_landmarks = {
    '1': {
        'left': 0,
        'right': 224,
        'upper': 13,
        'lower': 209
        },
    '2': {
        'left': 0,
        'right': 224,
        'upper': 12,
        'lower': 210
        },
    '3': {
        'left': 0,
        'right': 224,
        'upper': 12,
        'lower': 212
        }
    }