import glb
import os
import json
import time
from utils import funcs
from processing.context_builder import ContextBuilder
from processing.query_builder import QueryBuilder
from processing.prompt_builder import PromptBuilder
from llm_api import LLMAPI

llm_api = LLMAPI()

latent_nn_index = 5
llm_provider = glb.LLMProviders.together_ai

models = [
    'meta-llama/Meta-Llama-3.1-405B-Instruct-Turbo',
    'meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo',
    'meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo',
    'meta-llama/Llama-3-70b-chat-hf',
    'Qwen/Qwen2-72B-Instruct',
    'mistralai/Mixtral-8x7B-Instruct-v0.1',
    ]   

def get_test_cases():
    test_cases = {}
    filenames = os.listdir(glb.cases_dir)
    for filename in filenames:
        path = os.path.join(glb.cases_dir, filename)
        _case = funcs.open_json(path)
        if 'is_test' in _case:
            test_case_id, _ = os.path.splitext(filename)
            test_cases[test_case_id] = _case
    return test_cases   

def save_run(run_index):
    
    context_builder = ContextBuilder(latent_nn_index, only_labelled=False)
    query_builder  = QueryBuilder()
    prompt_builder = PromptBuilder(query_builder, context_builder)
    role = prompt_builder.get_role()
    context_top_k = 3
    test_cases = get_test_cases()
    
    for model in models:
        model_name = model.split('/')[-1]
        print('model {}'.format(model))
       
        path = os.path.join(glb.results_dir, 'llm-{}.json'.format(model_name))
        if os.path.exists(path):
           with open(path, 'r') as file:
               results = json.load(file)
        else:        
            results = [None] * len(glb.test_case_seeds)
        result = []    
        for j, test_case_id in enumerate(test_cases):
            test_case = test_cases[test_case_id]
            print('test case {}'.format(j))
            prompt_builder.set_new_case(test_case)
            prompt_rag_off = prompt_builder.get_prompt(context_top_k=None)
            prompt_rag_on = prompt_builder.get_prompt(context_top_k=context_top_k)
            test_case_result = {
                'case_id': test_case_id,
                'prompts': { 'rag_off': prompt_rag_off,  'rag_on': prompt_rag_on},
                'responses': {}
                    }
            for prompt_type, prompt in test_case_result['prompts'].items():
                if prompt_type not in test_case_result['responses']:
                    test_case_result['responses'][prompt_type] = {}
                if glb.count_llm_queries == 30:
                    time.sleep(120)
                    glb.count_llm_queries = 0
                if llm_provider == glb.LLMProviders.together_ai and glb.count_llm_queries == 600:
                    time.sleep(120)
                    glb.count_llm_queries = 0    
                time.sleep(0.1)    
                response = llm_api.get_response(llm_provider, model, role, prompt)
                test_case_result['responses'][prompt_type]= { 'response': response, 'success' : None }
                glb.count_llm_queries+=1
            result.append(test_case_result)   
            
        results[run_index] = result
        funcs.save_json(results, path)
          