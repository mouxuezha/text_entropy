# 这个的说法是，做一个基于大模型的事实核查的工作流。本质上有意义的就是提示词
# 几种形式：
# 1，输入一个概念，检索一通之后给出其离散化的“概念存在的置信度”，为不可能可能很可能。带检索的
# 2，输入一个命题，判断对不对
import sys,os
current_path = os.path.dirname(__file__)
root_path = os.path.abspath(os.path.dirname(current_path) + os.path.sep + ".")
sys.path.append(root_path)

from model_communication.model_communication import ModelCommOpenAI
from text_transfer.text_transfer import text_transfer

class fact_check():

    def __init__(self):
        # 这个相当于是一个工作流，封装了一些提示词。
        self.model_communication = ModelCommOpenAI(model_name='qianwen_search')
        self.text_transfer = text_transfer()
        self.config_dict = {}
        pass
    
    def get_propositions(self,text,n=10):
        # 这个是从一段文字里面提出结构化的命题来。
        proposition_list = [] 
        # proposition_single = {"描述": str ， "真值"： bool}

        system_prompt = "在数理逻辑中，命题是一个陈述句，这个陈述句必须能判断真假，而且其真值是唯一的。接下来我将给出一段待处理文字，请从文字中提取出"+str(n)+"个命题，每个命题用一句话描述，并根据待处理文字的语义，给出每个命题的真值。不要重复，且尽量给出原子命题，仅在必要时引入逻辑连接词（与或非等）、量词（全程量词、存在量词）等。请将结果以JSON的形式给出，格式如下：[{'描述': '命题1', '真值': True}, {'描述': '命题2', '真值': False},...] \n\n"

        user_prompt = "待处理文字如下：" + text

        input_promt = system_prompt + user_prompt

        jieguo_str = self.model_communication.communicate_with_model(input_promt,enable_search=True)

        proposition_list = self.text_transfer.get_json_list_from_str(jieguo_str)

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
        # {"名称":str,"内涵":str}

        system_prompt = "概念反映事物特有属性或本质属性,具备两个逻辑特征即内涵和外延，内涵指概念所反映的对象的特有属性或本质属性，外延指具有概念所反映的本质属性的全部对象。接下来我将给出一段待处理文字，请从文字中提取出"+str(n)+"个概念，为每个概念确定一个名称，并结合上下文总结其内涵为一句话。请将结果以JSON形式给出，格式如下：[{'名称': '概念1', '内涵': '概念1的内涵'}, {'名称': '概念2', '内涵': '概念2的内涵'},...] \n\n"
        user_prompt = "待处理文字如下：" + text

        input_promt = system_prompt + user_prompt

        jieguo_str = self.model_communication.communicate_with_model(input_promt,enable_search=True)
        
        concept_list = self.text_transfer.get_json_list_from_str(jieguo_str)

        return concept_list

    def check_concept_single(self,concept):
        # 先检索一个广泛存在的对这个概念的论述，然后再跟文段里提出来的凑个定义拿去弄个命题然后去用大模型事实核查。
        pass

if __name__ == "__main__":
    shishi = fact_check()
    from text_transfer.demo_prompts import demo_prompt
    demo = demo_prompt()
    text_tag = ["官八股","文艺辞藻","术语堆叠","飞机" ,"智能","文科","相加"]
    flag = 0 
    if flag == 0:
        text = demo.get_text(text_tag[3])
        jieguo = shishi.get_propositions(text,n=5)
        jieguo = shishi.get_concepts(text,n=5)
        print(str(jieguo))
        # 好家伙，顺利得超乎想象。
