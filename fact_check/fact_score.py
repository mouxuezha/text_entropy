# 功能分离一下，这个是专门管怎么根据事实核查结果来赋分的。
# 以及分数和结果的记录啥的都放这个里面，存取一个大的JSON
import json

class fact_score:
    def __init__(self):
        self.save_location = "auto_test\fact_score_data.json"
        
        # 如果那个JSON已经有了，就读取进来。如果没有，就初始化为一个空的JSON。
        try:
            with open(self.save_location, "r") as f:
                self.score_data = json.load(f)
        except:
            self.score_data = {}

        pass

    def get_score_proposition(self,check_proposition_list):
        # 根据事实核查结果的命题部分，来算个分数。

        # 命题核查如果成立，就认为分数是正的，不成立就给负的。“不确定、较可能、很可能”，分别给不同的分值。
        
        score_proposition = 0 

        geshu = len(check_proposition_list) # 根据命题个数做一个归一化
        
        for check_proposition in check_proposition_list:
            jieguo_single = check_proposition["核实"]
            if not("真值" in jieguo_single):
                # 那就是前面出现异常了，没有成功核实
                print("fact_score:前面出现异常了，没有成功核实")
                pass 
            else:
                if jieguo_single["真值"] == True:
                    # 那就认为命题核实为真
                    pass
                    if jieguo_single["置信度"] == "不确定":
                        score_proposition += 0.5 / geshu
                    elif jieguo_single["置信度"] == "较可能":
                        score_proposition += 1 / geshu
                    elif jieguo_single["置信度"] == "很可能":
                        score_proposition += 2 / geshu
                elif jieguo_single["真值"] == False:
                    # 那就认为命题核实为假
                    if jieguo_single["置信度"] == "不确定":
                        score_proposition += -0.5 / geshu
                    elif jieguo_single["置信度"] == "较可能":
                        score_proposition += -1 / geshu
                    elif jieguo_single["置信度"] == "很可能":
                        score_proposition += -2 / geshu
            
        return score_proposition
    
    def get_score_fact(self,check_fact_list):
        # 根据事实核查结果的事实部分，来算个分数。

        # 事实核查如果成立，就认为分数是正的，不成立就给负的。“不确定、较可能、很可能”，分别给不同的分值。

        score_fact = 0

        # 其实完全可以复用命题部分的代码
        score_fact = self.get_score_proposition(check_fact_list)

        return score_fact
    
    def save_score_data(self,name,score,check_proposition_list,check_fact_list):
        # 保存分数数据
        self.score_data[name] = {
            "score":score,
            "check_proposition_list":check_proposition_list,
            "check_fact_list":check_fact_list
        }

        with open(self.save_location, "w") as f:
            json.dump(self.score_data, f, ensure_ascii=False, indent=4)

        pass

if __name__ == "__main__":
    pass