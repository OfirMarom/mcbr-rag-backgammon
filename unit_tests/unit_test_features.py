from game.position import Position
from analysis.feature_extractor import FeatureExtractor

#4BwcwAw4Bx8wGA
position = Position(gnubg_id='po1wADZsO5gDIA')    
position.print()

count = FeatureExtractor.count_features()
count_per_player = int(count/2)
feature_extractor = FeatureExtractor(position,  apply_scaling=True, verbose=True)
feature_vector = feature_extractor.get()

print('all')
print(feature_vector)

print('player0')
print(feature_vector[0:count_per_player])

print('player1')
print(feature_vector[count_per_player:])



