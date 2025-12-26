# 把数据分析的统一找一个地方放一下
import os.path
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from post_process.huatu import huatu


class post_analysis():
    def __init__(self):
        self.save_location = "auto_test/post_process/"
        pass

    def show_jieguo_cmd(self, text_tags,process_dict):
        # 这个是在命令行里直接把结果打印出来，比JSON更加方便查看
        for text_tag_single in text_tags:
            process_dict_single = process_dict[text_tag_single]
            entropy_score = process_dict_single["jieguo"]["entropy_score"]
            try:
                fact_score_jieguo = process_dict_single["jieguo"]["fact_score_jieguo"]
            except:
                fact_score_jieguo = process_dict_single["fact_score_jieguo"]
            print("测例为“"+text_tag_single+"”, 熵值综合打分为"+str(round(entropy_score,3))+",   事实综合打分为"+str(round(fact_score_jieguo,3)))
        pass
    
    def huatu_radar(self,text_tags,process_dict):
        # 这个是画雷达图

        labels_list = ["H_Bigram","H_Ngram2","H_Character","Concentration","TF-IDF Concentration","KL Divergence"] 
        
        # 每个Tag画一张，用它的tag命名。
        huatu_tool = huatu(0)
        values_list = []
        for tag_single in text_tags:
            values_list.append(process_dict[tag_single]["jieguo"]["get_entropy"])
        
        values_list = huatu_tool.norm_values(values_list)
        
        huatu_tool.huatu_radar(values_list,labels_list,tags=text_tags)   # 这个是画个全的
        
        for i in range(len(text_tags)):
            # 这个是每个的画到自己的里面
            tag_single = text_tags[i]
            huatu_tool.title = tag_single
            huatu_tool.huatu_radar([values_list[i]],labels_list,tags=[tag_single])
        pass

    def del_certain_data(self,values_list,labels_list,index_ignore=[]):
        # 专门来一个"删除特定维度数"的，

        for value_single in values_list:
            value_single  = [x for x in value_single if x not in index_ignore]

        labels_list =  [x for x in value_single if x not in labels_list]

        return values_list,labels_list