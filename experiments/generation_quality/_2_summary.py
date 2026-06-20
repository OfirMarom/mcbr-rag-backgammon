import warnings
warnings.simplefilter(action='ignore', category=FutureWarning)
import glb
import os
from utils import funcs
from rouge_score.rouge_scorer import RougeScorer
import copy
import numpy as np
import nltk
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import bert_score
from transformers import logging

logging.set_verbosity_error() 

nltk.download('punkt')

filenames = os.listdir(glb.results_dir)
filenames = [filename for filename in filenames if filename.startswith('llm-')]

rouge_scorer = RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)

ss_model1 = SentenceTransformer('all-mpnet-base-v2')
ss_model2 = SentenceTransformer('all-roberta-large-v1')
ss_model3 = SentenceTransformer('all-MiniLM-L12-v2')

metrics ={'rouge1': [], 
          'rouge2': [], 
          'rougeL':[],
          'all-mpnet-base-v2': [],
          'all-roberta-large-v1': [],
          'all-MiniLM-L12-v2': [],
          'bert_score': []
          } 

def get_rouge(ref_answer, gen_answer):
    rouge = rouge_scorer.score(ref_answer, gen_answer)
    return rouge['rouge1'].fmeasure, rouge['rouge2'].fmeasure, rouge['rougeL'].fmeasure

def get_semantic_sim(ref_answer, gen_answer, ss_model):
    ref_tokens = sent_tokenize(ref_answer)
    gen_tokens = sent_tokenize(gen_answer)
    ref_embeddings = ss_model.encode(ref_tokens) 
    gen_embeddings = ss_model.encode(gen_tokens)
    ref_embeddings = np.mean(ref_embeddings, axis=0)
    gen_embeddings = np.mean(gen_embeddings, axis=0)
    score = cosine_similarity([ref_embeddings], [gen_embeddings])
    return score[0][0]       

def get_bert_score(ref_answer, gen_answer):
    precision, recall, f1_score = bert_score.score([gen_answer], [ref_answer], lang='en', verbose=False)
    return f1_score.numpy()[0]
    
for filename in filenames:
    base_filename, _ = os.path.splitext(filename)
    model = base_filename[4:]
    scores = {}
    path = os.path.join(glb.results_dir, filename)
    results = funcs.open_json(path)
    results = [result for result in results if result is not None]
    print(len(results))
    for result in results:
        run_scores = {}
        for test_case_result in result:
            for prompt_type in test_case_result['responses']:
                if prompt_type not in scores:
                    scores[prompt_type] = copy.deepcopy(metrics)
                if prompt_type not in run_scores:
                    run_scores[prompt_type] = copy.deepcopy(metrics)
                case_id = test_case_result['case_id']
                case_path = os.path.join(glb.cases_dir, case_id + '.json')
                _case = funcs.open_json(case_path)
                ref_answer = _case['analysis']
                gen_answer = test_case_result['responses'][prompt_type]['response']
                
              
                rouge1, rouge2, rougeL = get_rouge(ref_answer, gen_answer)
                bert_score_f1 = 0#get_bert_score(ref_answer, gen_answer)
                ss1 = 0#get_semantic_sim(ref_answer, gen_answer, ss_model1)
                ss2 = 0#get_semantic_sim(ref_answer, gen_answer, ss_model2)
                ss3 = get_semantic_sim(ref_answer, gen_answer, ss_model3)
                
                
                
                run_scores[prompt_type]['rouge1'].append(rouge1)
                run_scores[prompt_type]['rouge2'].append(rouge2)
                run_scores[prompt_type]['rougeL'].append(rougeL)
                run_scores[prompt_type]['all-mpnet-base-v2'].append(ss1)
                run_scores[prompt_type]['all-roberta-large-v1'].append(ss2)
                run_scores[prompt_type]['all-MiniLM-L12-v2'].append(ss3)
                run_scores[prompt_type]['bert_score'].append(bert_score_f1)
                
                
                # avg = (ss1 +ss2 + ss3) / 3
                
                # if avg < 0.5 and bert_score_f1 > 0.8:
                #     print('start')
                #     print(filename)
                #     print(avg)
                #     print(bert_score_f1)
                #     print(gen_answer)
                
                
        for prompt_type in run_scores:
             for metric in run_scores[prompt_type]:
                  scores[prompt_type][metric].append(np.mean(run_scores[prompt_type][metric]))     
    for prompt_type in scores:
          print()
          for metric in scores[prompt_type]:              
             mean = np.mean(scores[prompt_type][metric])
             print('{} {} {} {}'.format(model, prompt_type, metric, mean))
    print()
    print()
            
                