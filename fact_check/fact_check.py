# 这个的说法是，做一个基于大模型的事实核查的工作流。
# 几种形式：
# 1，输入一个概念，检索一通之后给出其离散化的“概念存在的置信度”，为不可能可能很可能。带检索的
# 2，输入一个命题，判断对不对
import sys,os
current_path = os.path.dirname(__file__)
root_path = os.path.abspath(os.path.dirname(current_path) + os.path.sep + ".")
sys.path.append(root_path)

from model_communication.model_communication import ModelCommOpenAI

class fact_check():

    def __init__(self):
        # 这个相当于是一个工作流，封装了一些提示词。
        self.model_communication = ModelCommOpenAI(model_name='qianwen_search')
        self.config_dict = {}
        pass
    
    def get_propositions(self,text,n=10):
        # 这个是从一段文字里面提出结构化的命题来。
        proposition_list = [] 
        # proposition_single = {"描述": str ， "真值"： bool}

        return proposition_list
    
    def check_proposition_single(self,proposition):
        # 这个是检查命题的真值。
        # 返回一个置信度dict。
        confidence_str = "" # 这个为真的可能程度，几乎不可能、有一定可能、很有可能。 

        return confidence_str
    
    def get_concepts(self,text,n=10):
        # 这个是借助大模型的威能，从一段文字中提取出概念。
        concept_list = [] # 这个是概念列表，每个概念是一个dict，包含概念名称和文段内的含义。
        # 后续背对背检索一个大模型对这个概念的含义，再组个命题拿去check一下，基本就还凑合了。

        return concept_list

    def check_concept_single(self,concept):
        # 先检索一个广泛存在的对这个概念的论述，然后再跟文段里提出来的凑个定义拿去弄个命题然后去用大模型事实核查。
        pass