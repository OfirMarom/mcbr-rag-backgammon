import glb
import os
import json
import numpy as np
import math
from utils import funcs
from processing.context_builder import ContextBuilder


top_ks = [1, 2, 3, 4, 5]   
context_builders = []

def load_context_builders():
    context_builders.clear()
    for i, weights in enumerate(glb.latent_weights):
        context_builder = ContextBuilder(i, only_labelled=True)
        context_builders.append(context_builder)

def is_relevant(test_case, solved_case):
    return test_case['label'] == solved_case['label']
    
def get_test_cases():
    test_cases = []
    filenames = os.listdir(glb.cases_dir)
    for filename in filenames:
        path = os.path.join(glb.cases_dir, filename)
        _case = funcs.open_json(path)
        if 'is_test' in _case:
            test_cases.append(_case)
    return test_cases    

def get_precision_at_k(test_case, k, context_builder_index):
    context_builder = context_builders[context_builder_index]
    context_builder.set_new_case(test_case)
    contexts = context_builder.get_contexts(k)
    relevant_list = [i for i, context in enumerate(contexts) if is_relevant(test_case, context)]
    n_relevant = len(relevant_list)
    precision = n_relevant / k
    return precision  

def get_recall_at_k(test_case, k, context_builder_index):
    context_builder = context_builders[context_builder_index]
    context_builder.set_new_case(test_case)
    contexts = context_builder.get_contexts(k)
    relevant_list = [i for i, context in enumerate(contexts) if is_relevant(test_case, context)]
    n_relevant = len(relevant_list)
    solved_cases = list(context_builder.d_case.values())
    total_relevant_list = [i for i, _case in enumerate(solved_cases) if is_relevant(test_case, _case)]
    total_relevant = len(total_relevant_list)
    if total_relevant == 0:
        recall = 0
    else:    
        recall = n_relevant / total_relevant
    return recall

def get_mean_reciprocal_rank(test_case, k, context_builder_index):
    context_builder = context_builders[context_builder_index]
    context_builder.set_new_case(test_case)
    contexts = context_builder.get_contexts(k)
    relevant_list = [i for i, context in enumerate(contexts) if is_relevant(test_case, context)]
    if not relevant_list:
        return 0
    else:
        return 1 / (min(relevant_list) + 1)
    
def get_normalized_discounted_cumulative_gain(test_case, k, context_builder_index):
    context_builder = context_builders[context_builder_index]
    context_builder.set_new_case(test_case)
    contexts = context_builder.get_contexts(k)
    relevant_list = [i for i, context in enumerate(contexts) if is_relevant(test_case, context)]
    dcg = 0
    idcg = 0
    for i in range(k):
        rank = i + 1
        rel_score = 1 if i in relevant_list else 0
        dcg += rel_score /  math.log2(rank+1) 
        idcg += 1 / math.log2(rank+1) 
    ndcg = dcg / idcg    
    return ndcg     


def get_metrics(test_cases, k, context_builder_index):
    metrics = { 'precision': [], 
                'recall': [],
                'f1_score': [],
                'mrr': [],
                'ndcg': []
               }
    for test_case in test_cases:
       precision = get_precision_at_k(test_case, k, context_builder_index)
       recall = get_recall_at_k(test_case, k, context_builder_index)
       f1_score = 0 if precision + recall == 0 else  2 * (precision * recall) / (precision + recall)
       mrr = get_mean_reciprocal_rank(test_case, k, context_builder_index)
       ndcg = get_normalized_discounted_cumulative_gain(test_case, k, context_builder_index)
       metrics['precision'].append(precision)
       metrics['recall'].append(recall)
       metrics['f1_score'].append(f1_score)
       metrics['mrr'].append(mrr)
       metrics['ndcg'].append(ndcg)
    for key, val in metrics.items():
         metrics[key] = np.mean(val)
         
    return metrics   
                   
    
def save_run(run_index):
    load_context_builders()
    path = os.path.join(glb.results_dir, 'retrieval_data.json')
    if os.path.exists(path):
       with open(path, 'r') as file:
           results = json.load(file)
    else:        
        results = [None] * len(glb.test_case_seeds)
    test_cases = get_test_cases()
    result = {}
    for k in top_ks:
        if k not in result:
            result[k] = {}    
        for i in range(len(glb.latent_weights)):
            metrics = get_metrics(test_cases, k, i)
            result[k][i] = metrics
    results[run_index] = result 
    funcs.save_json(results, path)
                
    