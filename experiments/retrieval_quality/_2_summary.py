import glb
import os
import json
import numpy as np
       
path = os.path.join(glb.results_dir, 'retrieval_data.json')

with open(path, 'r') as file:
    results = json.load(file)
    
results = [result for result in results if result is not None]   
print(len(results))

summary = {}
summary2 = {}

for result in results:
    for k in result:
        if k in ['7', '10']:
            continue
        if k not in summary:
            summary[k] = {}
        for sim_method in result[k]:
            if sim_method not in summary[k]:
                summary[k][sim_method] = {key: [result[k][sim_method][key]] for key in result[k][sim_method]}
            else:
                summary[k][sim_method] = {key: summary[k][sim_method][key] + [result[k][sim_method][key]] for key in result[k][sim_method]} 
                
print('num')
print(len(results))          
              
print('Mean')        
for k in summary:
    for sim_method in summary[k]:
        if sim_method not in summary2:
            summary2[sim_method] = {}
        for metric in summary[k][sim_method]:
            if metric not in summary2[sim_method]:
                summary2[sim_method][metric] = []
            mean = np.mean(summary[k][sim_method][metric])
            weights = glb.latent_weights[int(sim_method)]
            summary2[sim_method][metric].append(mean)
            print('{} {} {} {}'.format(k, str(weights), metric, mean))
    
    
print('Mean2') 
for sim_method in summary2:   
    for metric in summary2[sim_method]:
        mean = np.mean(summary2[sim_method][metric])
        weights = glb.latent_weights[int(sim_method)]
        print('{} {} {}'.format(str(weights), metric, mean))
            
    
