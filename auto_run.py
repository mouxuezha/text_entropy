# 这个是主函数，没啥好说的。
import os.path
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fact_check.fact_score import fact_score
from fact_check.fact_check import fact_check
from entropy_evaluate.entropy_calculate import entropy_calculate
from entropy_evaluate.entropy_score import entropy_score
from text_transfer.demo_prompts import demo_prompt
    
# 反对无限制的叠床架屋，这个就直接是到时候点起来重复做实验的了
import json

class auto_run():
    def __init__(self):
        self.entropy_score = entropy_score()
        self.entropy_calculate = entropy_calculate()
        self.fact_check = fact_check()
        self.fact_score = fact_score()
        self.process_dict = {} # 这个标记要弄哪些、哪些已经弄完了。这个也是存一下
        self.process_location = "auto_test\process_dict.json"
        self.demo = demo_prompt()
        self.config_dict = {} 
        self.config_dict["n_Ngram"] =2
        self.config_dict["n_propositions"] = 5 
        self.config_dict["n_concepts"] = 5
        pass 

    def reset_process_dict(self,target_name_list):
        # 把要处理的名字都弄进来。记载各个部分都处理完没有
        for target_name_single in target_name_list:
            self.process_dict[target_name_single] = {"entropy_calculate":False,
                                                     "get_propositions":False,
                                                     "get_concepts":False,
                                                     "check_propositions":False,
                                                     "check_concepts":False,
                                                     "all_done":False,
                                                     "jieguo":{}}
        
        # 逻辑上应该是以这个为主。这里reset了就应该相应重新计算entropy_score和fact_score
        # 这里来一个统一存结果的算了，断点续算能续上一点儿是一点儿。

    def set_reference(self):
        # 这个是设置分数的参考的。

        # 道理上应该是找一堆参考数据先算半天，把参考值算出来然后set进去。
        self.entropy_score.set_reference()

    def run_entropy_single(self,text_tag):
        text = self.demo.get_text(text_tag)
        H_Bigram = self.entropy_calculate.calculate_Bigram(text)
        H_Ngram2 = self.entropy_calculate.calculate_Ngram(text,n=self.config_dict["n_Ngram"])
        H_zi = self.entropy_calculate.calculate_zi_entropy(text)
        bili = self.entropy_calculate.calculate_concentration(text)
        tfidf = self.entropy_calculate.calculate_tfidf_concentration([text])
        kl = self.entropy_calculate.calculate_kl_divergence(text)
        return H_Bigram,H_Ngram2,H_zi,bili,tfidf,kl
    
    def run_fact_single(self,text_tag):
        text = self.demo.get_text(text_tag)
        if self.process_dict[text_tag]["get_propositions"]== False: # 这些都是服务于断点续算的，大模型的API靠谱程度并不那么高。
            jieguo1 = self.fact_check.get_propositions(text,n=self.config_dict["n_propositions"])
            self.process_dict[text_tag]["jieguo"]["get_propositions"] = jieguo1
        else:
            jieguo1 = self.process_dict[text_tag]["jieguo"]["get_propositions"]
        
        if self.process_dict[text_tag]["get_concepts"]== False:
            jieguo2 = self.fact_check.get_concepts(text,n=self.config_dict["n_concepts"])
            self.process_dict[text_tag]["jieguo"]["get_concepts"] = jieguo2
        else:
            jieguo2 = self.process_dict[text_tag]["jieguo"]["get_concepts"]

        print(str(jieguo1))
        print(str(jieguo2))
        
        check_jieguo1 = [] 
        check_jieguo2 = []

        if self.process_dict[text_tag]["check_proposition"]== False:
            for i in range(len(jieguo1)):
                check_jieguo1_single = self.fact_check.check_proposition_single(jieguo1[i])
                check_jieguo1.append(check_jieguo1_single)
            self.process_dict[text_tag]["jieguo"]["check_propositions"] = check_jieguo1
        else:
            # 目前感觉理论上不会到这里，总之先写着吧
            check_jieguo1 = self.process_dict[text_tag]["jieguo"]["check_propositions"]

        for i in range(len(jieguo2)):
            check_jieguo2_single = self.fact_check.check_proposition_single(jieguo2[i])
            check_jieguo2.append(check_jieguo2_single)

        return check_jieguo1,check_jieguo2 # 分开，计算是计算，合分是合分。
    
    def check_all_done(self,text_tag):
        # 在且只在这里面check是不是all done了。
        if self.process_dict[text_tag]["entropy_calculate"] == True and self.process_dict[text_tag]["get_propositions"] == True and self.process_dict[text_tag]["get_concepts"] == True and self.process_dict[text_tag]["check_propositions"] == True and self.process_dict[text_tag]["check_concepts"] == True:
            self.process_dict[text_tag]["all_done"] = True
        else:
            self.process_dict[text_tag]["all_done"] = False
        
        print(text_tag + " check_all_done: " + str(self.process_dict[text_tag]["all_done"]) )