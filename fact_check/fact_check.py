# 这个的说法是，做一个基于大模型的事实核查的工作流。本质上有意义的就是提示词
# 几种形式：
# 1，输入一个概念，检索一通之后给出其离散化的“概念存在的置信度”，为不可能可能很可能。带检索的
# 2，输入一个命题，判断对不对
import sys,os,copy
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
        # system_prompt = "在数理逻辑中，命题是一个陈述句，这个陈述句必须能判断真假，而且其真值是唯一的。接下来我将给出一个命题，请根据搜索结果，判断在一般语境下这个命题的真值（True或者False），并给出对该判断的置信度，置信度分为三个等级：不确定、较可能、很可能。当前我们关注的是科技、军事、企业管理等领域，判断真值时请结合该背景考虑，若出现哲学、文学等无关内容，请判为False。做出判断后，请以文本形式给出理由和依据。最后，请将结果以JSON的形式给出，格式如下：{'真值': bool, '置信度': str, '理由':'str'} \n\n"
        system_prompt = "在数理逻辑中，命题是一个陈述句，这个陈述句必须能判断真假，而且其真值是唯一的。接下来我将给出一个命题，请根据搜索结果，判断在一般语境下这个命题的真值（True或者False），并给出对该判断的置信度，置信度分为三个等级：不确定、较可能、很可能。做出判断后，请以文本形式给出理由和依据。最后，请将结果以JSON的形式给出，格式如下：{'真值': bool, '置信度': str, '理由':'str'} \n\n"        
        
        user_prompt = "待处理命题如下：" + proposition["描述"]
        

        input_promt = system_prompt + user_prompt

        jieguo_str = self.model_communication.communicate_with_model(input_promt,enable_search=True)

        proposition_jieguo = self.text_transfer.get_json_from_str(jieguo_str)

        proposition2 = copy.deepcopy(proposition)
        proposition2["核实"] = proposition_jieguo

        return proposition2
    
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

        # 先写一版复用概念判断的，看看效果，要是不好就再弄一个不复用概念判断的。

        # 上来先构建一下命题
        proposition_str = "概念“" + concept["名称"] + "”的内涵是“" + concept["内涵"] + "”。"
        proposition_here = {'描述': proposition_str, '真值': True}

        # 然后复用命题判断的那段程序。
        jieguo = self.check_proposition_single(proposition_here)

        return jieguo
    
    # 从功能区分的角度来看，这里面应该只管事实核查，而根据事实核查结果判分这步不应该放在这里面。

if __name__ == "__main__":
    shishi = fact_check()
    from text_transfer.demo_prompts import demo_prompt
    demo = demo_prompt()
    text_tag = ["官八股","文艺辞藻","术语堆叠","飞机" ,"智能","文科","相加"]
    flag = 1
    if flag == 0:
        text = demo.get_text(text_tag[2])
        jieguo1 = shishi.get_propositions(text,n=5)
        jieguo2 = shishi.get_concepts(text,n=5)
        print(str(jieguo1))
        print(str(jieguo2))
        # 好家伙，顺利得超乎想象。
        check_jieguo1 = shishi.check_proposition_single(jieguo1[0])
        check_jieguo2 = shishi.check_concept_single(jieguo2[0])
        print(str(check_jieguo1))
        print(str(check_jieguo2))
    elif flag == 1:
        jieguo1 = [{'描述': '量子涨落在非欧几里得拓扑结构中遭遇混沌蝴蝶的振翅频率时，多维时空褶皱会涌现出具有反身性特征的认知悖论。', '真值': False}, {'描述': '在超导石墨烯的赝势场中，存在非对称的量子隧穿效应。', '真值': True}, {'描述': '蒙特卡洛模拟显示，在德布罗意波包退相干过程中，拓扑绝缘体的表面态会自发产生具有分形特征的量子自旋液体。', '真值': True}, {'描述': '当纳米光子晶体中的等离激元与中微子振荡发生非弹性散射时，量子纠缠的保真度会以斐波那契数列的衰减模式趋近于阿列夫数集的势能极值。', '真值': False}, {'描述': '当微波背景辐射的各向异性与量子达尔文主义的退相干时间尺度达成黄金分割比例时，量子芝诺效应会触发具有负热容特征的玻色-爱因斯坦凝聚相变。', '真值': True}]
        jieguo2 = [{'名称': '量子涨落', '内涵': '指在量子真空中由于不确定性原理导致的能量和场的瞬时变化，能在非欧几里得拓扑结构中引发多维时空褶皱与认知悖论的涌现。'}, {'名称': '反身性认知悖论', '内涵': '指在量子系统与观察行为相互影响下产生的自我指涉式逻辑矛盾，表现为观测过程本身改变被观测的量子状态从而形成闭环因果。'}, {'名称': '量子自旋液体', '内涵': '一种在拓扑绝缘体表面态中自发产生的、具有分形特征且不发生对称性破缺的量子物态，表现出长程纠缠和非费米液体行为。'}, {'名称': '非局域纠缠', '内涵': '指量子系统中相距遥远的粒子之间仍保持关联的状态，其耦合特性可在卡拉比-丘流形的全息投影中体现为莫比乌斯环式结构。'}, {'名称': '量子芝诺效应', '内涵': '通过频繁测量抑制量子系统演化的过程，在特定条件下可触发具有负热容特征的玻色-爱因斯坦凝聚相变，打破经典热力学平衡。'}]
        check_jieguo1 = shishi.check_proposition_single(jieguo1[0])
        check_jieguo2 = shishi.check_concept_single(jieguo2[0])
        print(str(check_jieguo1))
        print(str(check_jieguo2)) 
