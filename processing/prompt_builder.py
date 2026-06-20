import json

class PromptBuilder():
    
    def __init__(self, query_builder, context_builder=None):
        self.query_builder = query_builder
        self.context_builder = context_builder
        
    def set_new_case(self, new_case):
        self.query_builder.set_new_case(new_case)
        if self.context_builder is not None:
            self.context_builder.set_new_case(new_case)
        
     
    def _get_context(self, context):
        return (
            '{}.'
            '\n'
            'Player {} rolls {} and moves {}. '
            '\n'
            'Expert Analysis: {}'    
            ).format(
                json.dumps(context['position_before'].to_dict()),
                str(context['player']),
                str(context['roll']),
                str(context['move']),
                str(context['analysis'])
                )
        
    def _get_contexts(self, top_k):
        contexts = self.context_builder.get_contexts(top_k)
        if len(contexts)==0:
            return ''
        context_str = ('START CONTEXT'
                       '\n'
                       'To help you answer the question, below are examples of similar positions analysed by expert human players.'
                       '\n'
                       )
        for i, context in enumerate(contexts):
            context_str += ('Example {}:'
                            '\n'
                            '{}'
                            '\n'
                ).format(str(i+1),
                         self._get_context(context)
                         )
        context_str += 'END CONTEXT'                 
        return context_str                 
                
        
    def get_role(self):
        return (
            'Your role is as a Backgammon expert that analyses positions and moves.'
            '\n'
            'Positions will be encoded in JSON format with points between 1 and 24 as well as the bar.'
            '\n'
            'For example: "1": {"X": 2} implies that X has two checkers on the 1-point, while "bar": {"O": 1, "X": 2} implies O has one checker on the bar and X has 2 checkers on the bar.'
            '\n'
            'When answering questions, please try keep your response to between 50 and 200 words long.'
            )
    
    def _get_question(self):
        query = self.query_builder.get_query()
        return (
            'START QUESTION'
            '\n'
            '{}'
            '\n'
            'END QUESTION'
            ).format(query)
        
        
    def get_prompt(self, context_top_k=None):
        prompt = (
            '{}'
            ).format(
                self._get_question()
                )
        
        if self.context_builder is None or context_top_k is None:
            return prompt
        
        prompt = (
            '{}'
            '\n\n'
            '{}'
            ).format(
                prompt,
                self._get_contexts(context_top_k)          
                )
        return prompt