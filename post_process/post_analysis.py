# 把数据分析的统一找一个地方放一下
import os.path
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from post_process.huatu import huatu
from text_transfer.demo_prompts import *

import copy
import numpy as np

class post_analysis():
    def __init__(self):
        self.save_location = "auto_test/post_process/"
        self.demo = demo_prompt()
        pass

    def show_jieguo_cmd(self, text_tags,process_dict):
        # 这个是在命令行里直接把结果打印出来，比JSON更加方便查看
        for text_tag_single in text_tags:
            process_dict_single = process_dict[text_tag_single]
            entropy_score = process_dict_single["jieguo"]["entropy_score"]
            try:
                fact_score_jieguo = process_dict_single["fact_score_jieguo"]
            except:
                fact_score_jieguo = 0

            print("测例为“"+text_tag_single+"”, 熵值综合打分为"+str(round(entropy_score,3))+",   事实综合打分为"+str(round(fact_score_jieguo,3)))
        pass
    
    def show_jieguo_repeat_cmd(self, text_tags, process_dict,repeat_times=5):
        # 对每个，分别算一下多次重复的结果的标注差、方差那些。
        for text_tag_single in text_tags:
            new_tags = [] 
            for i in range(repeat_times):
                new_tags.append(text_tag_single+"_"+str(i))
            
            # 然后把结果取出来：
            score_list = [] 
            for new_tag in new_tags:
                score_list.append(process_dict[new_tag]["fact_score_jieguo"])
            
            # 然后算一下方差标准差
            score_list = copy.deepcopy(score_list)
            score_list.sort()
            arr = np.array(score_list)

            var_total = np.var(arr)
            std_total = np.std(arr)     
            ave_total = np.mean(arr)

            print("测例为“"+text_tag_single+"”, 重复"+str(repeat_times)+"次，方差为"+str(round(var_total,3))+",   标准差为"+str(round(std_total,3))+", 平均值为"+str(round(ave_total,3))+",   最小值为"+str(score_list[0])+",   最大值为"+str(score_list[-1]))

        return var_total,std_total,ave_total,score_list[0],score_list[-1]
    
    def load_entropy_score(self, text_tags, process_dict):
        # 这个是提取熵值综合打分
        values_list = []
        for tag_single in text_tags:
            values_list.append(process_dict[tag_single]["jieguo"]["entropy_score"])
        return values_list

    def huatu_radar(self,text_tags:list,process_dict:dict,**kargs):
        # 这个是画雷达图

        # labels_list = [r'$H_{Bigram}$',r'$H_{Ngram2}$',r'$H_{Char}$',r'$C_{wf}$',r'$C_{TF-IDF}$',r'$D_{KL}$'] 
        labels_list = [r'$H_{Bigram}$',r'$H_{Bigram}$',r'$H_{Unigram}$',r'$C_{wf}$',r'$C_{TF-IDF}$',r'$D_{KL}$'] 

        index_ignore = [1] 
        
        # 每个Tag画一张，用它的tag命名。
        huatu_tool = huatu(0)
        values_list = []
        # 先把参考的弄进来
        if "values_reference" in kargs:
            values_list.append(kargs["values_reference"])
        for tag_single in text_tags:
            values_list.append(process_dict[tag_single]["jieguo"]["get_entropy"])

        # 得把参考的那个加进去才是比较阳间的说法。
        # 得先给出values_list后处理tags，不然都转成英文了寻址寻不到了。
        if "values_reference" in kargs:
            text_tags.insert(0,"参考")
        
        # 操作一番，把要除掉的维度除掉
        # values_list,text_tags=self.del_certain_data(values_list=values_list,text_tags=text_tags,index_ignore=index_ignore)
        values_list,labels_list=self.del_certain_data2(values_list=values_list,labels_list=labels_list,index_ignore=index_ignore)

        for i in range(len(text_tags)):
            text_tags[i] = self.demo.tag_to_English(text_tags[i])
        values_list = huatu_tool.norm_values(values_list)
        
        huatu_tool.huatu_radar(values_list,labels_list,tags=text_tags)   # 这个是画个全的
        
        for i in range(len(text_tags)):
            # 这个是每个的画到自己的里面
            tag_single = text_tags[i]
            huatu_tool.title = tag_single
            huatu_tool.huatu_radar([values_list[i]],labels_list,tags=[tag_single])
        pass
    
    def huatu_histogram(self,text_tags:list,process_dict:dict,**kargs):
        # 这个是画直方图的。
        huatu_tool = huatu(0)
        values_list = []
        huatu_tool.title = "huatu_histogram"
        
        # 把值取出来。
        for tag_single in text_tags:
            values_list.append(process_dict[tag_single]["jieguo"]["entropy_score"])
        if "values_list" in kargs:
            # 如果有输入的，就覆盖进去。这个用于服务于拿平均值画
            values_list = kargs["values_list"]

        for i in range(len(text_tags)):
            text_tags[i] = self.demo.tag_to_English(text_tags[i])
        values_list = huatu_tool.norm_values(values_list)
        values_list_new = [] 
        for value_single in values_list:
            values_list_new.append(float(value_single))

        
        huatu_tool.huatu_histogram(values_list_new,text_tags)   # 这个是画个全的
    
    def huatu_histogram_mul(self,text_tags:list,value_list_list :list,series_labels:list, **kargs ):
        
        huatu_tool = huatu(0)
        values_list = []
        huatu_tool.title = "huatu_histogram_mul"

        for i in range(len(text_tags)):
            text_tags[i] = self.demo.tag_to_English(text_tags[i])
        
        # 先全部归一化一遍。
        value_list_list_new = [] 
        for values_list_single in value_list_list:
            values_list = huatu_tool.norm_values(values_list_single)
            values_list_new = [] 
            for value_single in values_list:
                values_list_new.append(float(value_single))
            
            value_list_list_new.append(values_list_new)

        # 然后来画图，狠狠地画图。
        huatu_tool.huatu_histogram_mul(value_list_list_new,text_tags,series_labels)   # 这个是画个全的


    def huatu_histogram_fact(self,text_tags_input :list,process_dict:dict,**kargs):
        # 这个是事实核查部分的直方图，需要搞成线在中间、指定上下坐标系的
        huatu_tool = huatu(0)
        values_list = []
        huatu_tool.title = "huatu_histogram_fact"
        if "title" in kargs:
            huatu_tool.title = kargs["title"]
        # 先把值取出来。
        text_tags = copy.deepcopy(text_tags_input)
        # 把值取出来。
        for tag_single in text_tags:
            values_list.append(process_dict[tag_single]["jieguo"]["fact_score_jieguo"])
        
        for i in range(len(text_tags)):
            text_tags[i] = self.demo.tag_to_English(text_tags[i])
        # values_list = huatu_tool.norm_values(values_list) # 事实核查这这部分不归一化，直接来
        values_list_new = []   
        for value_single in values_list:
            values_list_new.append(float(value_single))
        
        if "values_list" in kargs:
            # 如果有输入的，就覆盖进去。这个用于服务于拿平均值画
            values_list_new = kargs["values_list"]
        if "ylim" in kargs:
            ylim = kargs["ylim"]
        else:
            ylim=[-2,2]
        if "histogram_color" in kargs:
            histogram_color = kargs["histogram_color"]
        else:
            histogram_color = "#39c5bb"

        huatu_tool.huatu_histogram(values_list_new,text_tags,histogram_color =histogram_color,ylim=ylim)   # 这个是画个全的

    def huatu_histogram_fact_repeat(self,text_tags:list,process_dict:dict,repeat_times = 5):
        # 就是生成一个新的tags，然后画。或者是用平均值来画，总之看呗。
        
        ave_list = [] 
        var_list = [] 
        for text_tag_single in text_tags:
            new_tags = []
            for i in range(repeat_times):
                new_tags.append(text_tag_single+"_"+str(i))

            # 然后画图
            self.huatu_histogram_fact(new_tags,process_dict,title = text_tag_single)
            
            var_total,std_total,ave_total,min_value,max_value = self.show_jieguo_repeat_cmd([text_tag_single],process_dict,repeat_times=repeat_times)
            ave_list.append(ave_total)
            var_list.append(var_total)

        # 然后画平均值
        self.huatu_histogram_fact(text_tags,process_dict,values_list=ave_list,title = "ave_all",ylim=[-2,2])
        self.huatu_histogram_fact(text_tags,process_dict,values_list=var_list,title = "var_all",ylim=[0,0.2],histogram_color="#800080")
            

    def del_certain_data(self,values_list,text_tags,index_ignore=[]):
        # 专门来一个"删除特定维度数"的，明确一下，删每个candidate text里面的数据的维度，和删candidate text的个数，是显著不一样的。
        # 这里这个是前者。
        
        # 隔离一下，别直接改到不该改的地方
        values_list = copy.deepcopy(values_list)
        labels_list = copy.deepcopy(text_tags)

        value_single =  [value_single[x] for x in range(len(value_single)) if x not in index_ignore]
        labels_list =  [labels_list[x] for x in range(len(labels_list)) if x not in index_ignore]



        return values_list,labels_list
    
    def del_certain_data2(self,values_list,labels_list,index_ignore=[]):
        # 这个是删candidate text的个数，和删每个candidate text里面的数据的维度，是显著不一样的。
        # 这里这个是后者。

        # 隔离一下，别直接改到不该改的地方
        values_list = copy.deepcopy(values_list)
        labels_list = copy.deepcopy(labels_list)
        
        values_list_new = []
        # 这个的区别在于，要删的是每一个里面的
        for value_single in values_list:
            # 尼玛的这会儿又不传引用了？这python搞的什么
            value_single  = [value_single[x] for x in range(len(value_single)) if x not in index_ignore]
            values_list_new.append(value_single)
            pass 
            

        labels_list =  [labels_list[x] for x in range(len(labels_list)) if x not in index_ignore]
        
        print("del_certain_data2: index_ignore is"+str(index_ignore))

        return values_list_new,labels_list       

