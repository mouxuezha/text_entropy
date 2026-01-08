import json

class entropy_score:
    def __init__(self):
        # self.save_location = "auto_test\entropy_score_data.json"
        self.reference_location = "auto_test/entropy_score_reference.json"
        
        # # 如果那个JSON已经有了，就读取进来。如果没有，就初始化为一个空的JSON。
        # try:
        #     with open(self.save_location, "r") as f:
        #         self.score_data = json.load(f)
        # except Exception as e:
        #     print("load score_data error:",e)
        #     self.score_data = {}

        self.reference_dict = self.load_reference() # 这个记录各个值的参考，以跟数据集接近为佳。

    def get_entropy_score(self,**kargs):
        # 开始就设计成动态的。
        entropy_score_value = 0 
        if "H_Bigram" in kargs:
            # 
            entropy_score_value = entropy_score_value -10 *self.get_abs("H_Bigram",**kargs) + 0.1
        if "H_Ngram2" in kargs:
            entropy_score_value = entropy_score_value - 10 *self.get_abs("H_Ngram2",**kargs) + 0.1
        if "H_zi" in kargs:
            entropy_score_value = entropy_score_value - 10 *self.get_abs("H_zi",**kargs) + 0.1
        if "bili" in kargs:
            entropy_score_value = entropy_score_value - 10 *self.get_abs("bili",**kargs) + 0.1
        if "tfidf" in kargs:
            entropy_score_value = entropy_score_value - 10 *self.get_abs("tfidf",**kargs) + 0.1
        if "kl" in kargs:
            entropy_score_value = entropy_score_value - 10 *self.get_abs("kl",**kargs) + 0.1
        
        return entropy_score_value
    
    def get_abs(self,name,**kargs):
        # 这个是封存的阳间一点儿。
        jieguo = abs(kargs[name] - self.reference_dict[name])
        return jieguo
    
    def set_reference(self,**kargs):
        # 读进来
        for name_single in kargs:
            self.reference_dict[name_single] = kargs[name_single]
        # 保存
        with open(self.reference_location, "w") as f:
            json.dump(self.reference_dict, f, indent=4, ensure_ascii=False)

    def load_reference(self):
        # 读进来
        try:
            with open(self.reference_location, "r") as f:
                self.reference_dict = json.load(f)
        except Exception as e:
            print("load_reference error:",e)
            self.reference_dict = {}

        return self.reference_dict

    def get_reference_list(self):
        # 这个是把参考值取出来，配合后面画图用的。
        values_reference = [] 
        for name_single in self.reference_dict:
            values_reference.append(self.reference_dict[name_single])
        return values_reference