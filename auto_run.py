# 这个是主函数，没啥好说的。
import os.path
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fact_check.fact_score import fact_score
from fact_check.fact_check import fact_check
from entropy_evaluate.entropy_calculate import entropy_calculate
from entropy_evaluate.entropy_score import entropy_score
from text_transfer.demo_prompts import demo_prompt
from post_process.post_analysis import post_analysis
    
# 反对无限制的叠床架屋，这个就直接是到时候点起来重复做实验的了
import json,functools,time 

def timer_decorator(func):
    @functools.wraps(func)  # 保留原函数的元信息
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)  # 执行原函数
        end_time = time.perf_counter()
        elapsed_time = end_time - start_time
        print(f"函数 {func.__name__} 运行时间为: {elapsed_time:.6f} 秒")
        return result
    return wrapper


class auto_run():
    def __init__(self):
        self.entropy_score = entropy_score()
        self.entropy_calculate = entropy_calculate()
        self.fact_check = fact_check()
        self.fact_score = fact_score()
        self.process_dict = {} # 这个标记要弄哪些、哪些已经弄完了。这个也是存一下
        self.process_location = "auto_test/process_dict.json"
        self.demo = demo_prompt()
        self.config_dict = {} 
        self.config_dict["n_Ngram"] = 2
        self.config_dict["n_propositions"] = 5 
        self.config_dict["n_concepts"] = 5
        pass 

    def set_n_config(self,**kargs):
        # 这个专门来一个重新设定n的机制,别直接改类的成员变量。搞专业点。
        if "n_propositions" in kargs:
            self.config_dict["n_propositions"] = kargs["n_propositions"]
        if "n_concepts" in kargs:
            self.config_dict["n_concepts"] = kargs["n_concepts"]
        if "n_Ngram" in kargs:
            self.config_dict["n_Ngram"] = kargs["n_Ngram"]


    def reset_process_dict(self,target_name_list=["参考"],model="normal"):
        # 把要处理的名字都弄进来。记载各个部分都处理完没有
        for target_name_single in target_name_list:
            flag_reset = True
            if model == "normal":
                # 那就是常规模式，只把没有的初始化
                if target_name_single in self.process_dict:
                    flag_reset = False
                else:
                    flag_reset = True
            elif model == "force":
                flag_reset = True # 不管，全都初始化
            if flag_reset:
                self.process_dict[target_name_single] = {"entropy_calculate":False,
                                                        "get_propositions":False,
                                                        "get_concepts":False,
                                                        "check_propositions":False,
                                                        "check_concepts":False,
                                                        "all_done":False,
                                                        "jieguo":{}}
        
        # 逻辑上应该是以这个为主。这里reset了就应该相应重新计算entropy_score和fact_score
        # 这里来一个统一存结果的算了，断点续算能续上一点儿是一点儿。
    
    @timer_decorator
    def set_reference(self,model = "SSBooks",**kargs):
        # 这个是设置分数的参考的。
        
        # 上来还是得先把参考数据加载进来
        if model == "SSBooks":
            self.entropy_calculate.load_SSBooks(20)
        elif model == "THUCNnews":
            if "N_THUCNnews" in kargs:
                N_THUCNnews = kargs["N_THUCNnews"]
            else:
                N_THUCNnews = 2000 
            self.entropy_calculate.load_THUCNnews_random(N_THUCNnews) 

        self.reset_process_dict() # 默认的，重置为参考模式

        N_ave = 5 # 重新计算这么多次，取得平均值。

        data_list_list = [[] for _ in range(6)] # 有几个要标定的判据，这里就是几个空列表

        for i in range(N_ave):
            H_Bigram,H_Ngram2,H_zi,bili,tfidf,kl = self.run_entropy_single(text_tag="参考")
            data_single = [H_Bigram,H_Ngram2,H_zi,bili,tfidf[0],kl] 
            for i in range(len(data_list_list)): # 把它续到每一个自己的空列表里面。这么写能够少几行，所以这么写了。
                data_list_list[i].append(data_single[i])

        # 然后都算出所有的平均值
        reference_list = [] 
        for i in range(len(data_list_list)):
            reference_list.append(sum(data_list_list[i])/N_ave)
        
        # 道理上应该是找一堆参考数据先算半天，把参考值算出来然后set进去。
        self.entropy_score.set_reference(H_Bigram=reference_list[0],
                                         H_Ngram2=reference_list[1],
                                         H_zi=reference_list[2],
                                         bili=reference_list[3],
                                         tfidf=reference_list[4],
                                         kl=reference_list[5]
                                         ) # 这段还是不优雅，回头再看看怎么让它别那么累赘
    
    @timer_decorator
    def run_entropy_single(self,text_tag):

        if text_tag == "参考":
            # 从别的数据源里读取
            text = self.entropy_calculate.load_reference_text() # 这里面应该具备一定的随机性，来标记
        else:
            text = self.demo.get_text(text_tag)

        # 这里也弄一个“算过了就不重新计算”的机制
        flag_calculated = False
        if text_tag in self.process_dict:
            if self.process_dict[text_tag]["get_propositions"]== False:
                # 那就是这个还没算，得算
                flag_calculated = False
            else:
                # 那就是这个算过了
                flag_calculated = True
        else:
            # 那就是这个Tag还没初始化
            flag_calculated = False
        
        # 然后再统一处理一下。
        if flag_calculated == False:
            H_Bigram = self.entropy_calculate.calculate_Bigram(text)
            H_Ngram2 = self.entropy_calculate.calculate_Ngram(text,n=self.config_dict["n_Ngram"])
            H_zi = self.entropy_calculate.calculate_zi_entropy(text)
            bili = self.entropy_calculate.calculate_concentration(text)
            tfidf = self.entropy_calculate.calculate_tfidf_concentration([text])
            kl = self.entropy_calculate.calculate_kl_divergence(text)
            jieguo_list = [H_Bigram,H_Ngram2,H_zi,bili,tfidf,kl] 
            self.process_dict[text_tag]["jieguo"]["get_entropy"] = jieguo_list
        elif flag_calculated == True:
            jieguo_list = self.process_dict[text_tag]["jieguo"]["get_entropy"]
            H_Bigram,H_Ngram2,H_zi,bili,tfidf,kl = jieguo_list            

        return H_Bigram,H_Ngram2,H_zi,bili,tfidf,kl
    
    @timer_decorator
    def run_entropy_score(self,H_Bigram,H_Ngram2,H_zi,bili,tfidf,kl):
        # 这个是算分的
        jieguo = self.entropy_score.get_entropy_score(H_Bigram,H_Ngram2,H_zi,bili,tfidf,kl)

        return jieguo 
    
    @timer_decorator
    def run_fact_single(self,text_tag):
        text = self.demo.get_text(text_tag)
        if self.process_dict[text_tag]["get_propositions"]== False: # 这些都是服务于断点续算的，大模型的API靠谱程度并不那么高。
            jieguo1 = self.fact_check.get_propositions(text,n=self.config_dict["n_propositions"]) # 提取出命题，以备事实核查
            self.process_dict[text_tag]["jieguo"]["get_propositions"] = jieguo1
            self.process_dict[text_tag]["get_propositions"] = True
        else:
            jieguo1 = self.process_dict[text_tag]["jieguo"]["get_propositions"]
        
        if self.process_dict[text_tag]["get_concepts"]== False:
            jieguo2 = self.fact_check.get_concepts(text,n=self.config_dict["n_concepts"])# 提取出概念，以备事实核查
            self.process_dict[text_tag]["jieguo"]["get_concepts"] = jieguo2
            self.process_dict[text_tag]["get_concepts"]= True
        else:
            jieguo2 = self.process_dict[text_tag]["jieguo"]["get_concepts"]

        print(str(jieguo1))
        print(str(jieguo2))
        self.save_jieguo()

        check_jieguo1 = [] 
        check_jieguo2 = []

        if self.process_dict[text_tag]["check_propositions"]== False:
            for i in range(len(jieguo1)):
                check_jieguo1_single = self.fact_check.check_proposition_single(jieguo1[i])
                check_jieguo1.append(check_jieguo1_single)
            self.process_dict[text_tag]["jieguo"]["check_propositions"] = check_jieguo1
            self.process_dict[text_tag]["check_propositions"]=True
        else:
            # 目前感觉理论上不会到这里，总之先写着吧
            check_jieguo1 = self.process_dict[text_tag]["jieguo"]["check_propositions"]
        self.save_jieguo()

        if self.process_dict[text_tag]["check_concepts"]== False:
            for i in range(len(jieguo2)):
                check_jieguo2_single = self.fact_check.check_concept_single(jieguo2[i])
                check_jieguo2.append(check_jieguo2_single)
            self.process_dict[text_tag]["jieguo"]["check_concepts"] = check_jieguo2
            self.process_dict[text_tag]["check_concepts"]=True
        else:
            # 目前感觉理论上不会到这里，总之先写着吧
            check_jieguo2 = self.process_dict[text_tag]["jieguo"]["check_concepts"]
        self.save_jieguo()
        
        return check_jieguo1,check_jieguo2 # 分开，计算是计算，合分是合分。
    
    def check_all_done(self,text_tag):
        # 在且只在这里面check是不是all done了。
        if self.process_dict[text_tag]["entropy_calculate"] == True and self.process_dict[text_tag]["get_propositions"] == True and self.process_dict[text_tag]["get_concepts"] == True and self.process_dict[text_tag]["check_propositions"] == True and self.process_dict[text_tag]["check_concepts"] == True:
            self.process_dict[text_tag]["all_done"] = True
        else:
            self.process_dict[text_tag]["all_done"] = False
        
        print(text_tag + " check_all_done: " + str(self.process_dict[text_tag]["all_done"]) )
    
    def check_entropys_done(self,text_tags):
        # 如果所有的entropy相关的都算完了，就返回True，否则就返回False。
        flag_done = True
        for text_tag in text_tags:
            # 逻辑与运算，全部完成才是真的完成。
            flag_done = flag_done and self.process_dict[text_tag]["entropy_calculate"]
        
        return flag_done
    
    @timer_decorator
    def run(self,text_tags,model="SSBooks",**kargs):
        # 这个就是拟用于主要做实验的了，优化性能和断点续算，期望实现暴毙了之后点一下还能照着之前的继续算。
        
        # 要计算哪些，列表直接在这里改是不可取的，因为要兼顾独立的set reference
        
        try:
            if len(self.process_dict)==0:
                # 没有的话就加载，有的话就说明是别处加载过了。
                self.load_jieguo()
            else:
                print("auto_run: run之前已经加载了结果或处理了process_dict")
        except:
            print("auto_run: 没有加载结果，如果这不是第一把，那就有问题了。")
            pass 

        self.reset_process_dict(text_tags) # 默认的，重置为参考模式

        # 要是熵那部分没计算完，就先把数据集加载进来。否则就别加载。
        flag_entropys_done = self.check_entropys_done(text_tags)

        if not(flag_entropys_done): # 显然，这么写的话在这里可以简单地控制是开还是不开
            # 这个就是没算完，那就加载文本。
            if model=="SSBooks":
                self.entropy_calculate.load_SSBooks(20) 
            elif model=="THUCNnews":
                if "N_THUCNnews" in kargs:
                    N_THUCNnews = kargs["N_THUCNnews"]
                else:
                    N_THUCNnews = 2000 
                self.entropy_calculate.load_THUCNnews_random(N_THUCNnews) 
            # self.entropy_calculate.load_SSBooks(20)  # 用这个的话，加载文本很快，倒是就没什么特别的所谓了。
        
            # 然后算熵。
            for text_tag in text_tags:
                # 有返回值，但是既然已经成功记录在大的dict里面了，那么返回值的意义就不是那么大了。
                H_Bigram,H_Ngram2,H_zi,bili,tfidf,kl = self.run_entropy_single(text_tag)
        
                # 然后算分
                if type(tfidf) ==list:
                    tfidf=tfidf[0]
                entropy_jieguo = self.entropy_score.get_entropy_score(H_Bigram=H_Bigram,H_Ngram2=H_Ngram2,H_zi=H_zi,bili=bili,tfidf=tfidf,kl=kl)
                print(text_tag + " entropy_jieguo: " + str(entropy_jieguo))

                # 然后记录一下，算过了。
                self.process_dict[text_tag]["entropy_calculate"] = True
                self.process_dict[text_tag]["jieguo"]["get_entropy"] = [H_Bigram,H_Ngram2,H_zi,bili,tfidf,kl]
                self.process_dict[text_tag]["jieguo"]["entropy_score"] = entropy_jieguo
                self.save_jieguo()

        # 然后开始算事实核查。
        for text_tag in text_tags:
            check_jieguo1,check_jieguo2 = self.run_fact_single(text_tag)
            fact_jieguo = self.fact_score.get_score_fact(check_jieguo1+check_jieguo2)
            
            print(text_tag+" fact_jieguo="+str(fact_jieguo))

            # 然后记录结果
            self.process_dict[text_tag]["fact_score_jieguo"] = fact_jieguo # 历史遗留，这个是写多了。
            self.process_dict[text_tag]["jieguo"]["fact_score_jieguo"] = fact_jieguo
            self.save_jieguo()
        
        # 然后最后检测一下
        for text_tag in text_tags:
            self.check_all_done(text_tag)
    
    def run_repeat(self, text_tags,repeat_times=5):
        for tag_singe in text_tags:
            # 然后生成一个新的tag_list.
            new_tags = [] 
            for i in range(repeat_times):
                new_tags.append(tag_singe+"_"+str(i))
            
            # 如果需要的话，重新来一下
            shishi.reset_fact_check(new_tags)
            
            # 然后开始，狠狠计算。
            self.run(new_tags)


    def reset_fact_check(self,text_tags):
        try:
            self.load_jieguo()
        except:
            print("auto_run: 没有加载结果，如果这不是第一把，那就有问题了。")
            pass

        # 重置这部分的事实核查标志位。
        for key_single in text_tags:
            self.process_dict[key_single]["get_propositions"] = False
            self.process_dict[key_single]["get_concepts"] = False
            self.process_dict[key_single]["check_propositions"] = False
            self.process_dict[key_single]["check_concepts"] = False
            print("finish reset_fact_check "+key_single)
    
    def reset_entropy(self,text_tags):
        # 这个是重置统计学方法部分的，用于计算“换个数据库”之后的情况。
        try:
            self.load_jieguo()
        except:
            print("auto_run: 没有加载结果，如果这不是第一把，那就有问题了。")
            pass        
        # 重置这部分的统计方法标志位
        for key_single in text_tags:
            self.process_dict[key_single]["entropy_calculate"] = False
            print("finish reset_entropy "+key_single)

    def save_jieguo(self):
        # 多存，好好存
        with open(self.process_location, "w") as f:
            json.dump(self.process_dict, f, indent=4, ensure_ascii=False)
        print("auto_run: 结果已保存...")
    
    def load_jieguo(self,process_location=""):
        
        if os.path.exists(process_location):
            load_location = process_location
        else:
            load_location = self.process_location

        with open(load_location, "r") as f:
            self.process_dict = json.load(f)
        print("auto_run: 结果已加载...")

    def run_post(self,text_tags,repeat_times=5):
        # 画图啥的就在这里面调用了，还有数据分析的。

        self.load_jieguo() # 这个必须成功load结果，不然就小丑了，所以不加异常处理

        self.post_analysis = post_analysis() # 突出一个解耦，

        self.post_analysis.show_jieguo_cmd(text_tags,self.process_dict)
        # 再来一个可视化重复试验结果的。
        try:
            self.post_analysis.show_jieguo_repeat_cmd(text_tags,self.process_dict,repeat_times=repeat_times)
        except:
            print("auto_run: 没有重复试验结果，所以不输出重复取平均之类的东西了。")
            pass

        # 这个是要了参考的
        # values_reference = self.entropy_score.get_reference_list() # 从它应该在的地方，把reference取出来
        # self.post_analysis.huatu_radar(text_tags,self.process_dict,values_reference=values_reference)
        
        # 这个是不要参考的
        # self.post_analysis.huatu_radar(text_tags,self.process_dict)

        # 来个画直方图的。这个是统计分数的直方图
        # self.post_analysis.huatu_histogram(text_tags,self.process_dict)

        # 这个是画一个事实核查部分的直方图
        # self.post_analysis.huatu_histogram_fact(text_tags,self.process_dict)

        # 来个画重复测试部分的直方图的。
        self.post_analysis.huatu_histogram_fact_repeat(text_tags,self.process_dict,repeat_times=repeat_times)
        
        # 这个是画统计部分换了参数之后的直方图。
        # self.run_post_histogram_mul(text_tags)

        pass

    def run_post_histogram_mul(self,text_tags):
        # 这个是画多组数据的并列的直方图的。这个得从读取数据开始弄了。
        location_list = [] 
        location_list.append(r"D:\EnglishMulu\text_entropy\auto_test\一些有意义的结果\2026年1月边写边画\用了THUCNnews\2000个")
        location_list.append(r"D:\EnglishMulu\text_entropy\auto_test\一些有意义的结果\2026年1月边写边画\用了THUCNnews\3000个")
        location_list.append(r"D:\EnglishMulu\text_entropy\auto_test\一些有意义的结果\2026年1月边写边画\用了THUCNnews\4000个")
        location_list.append(r"D:\EnglishMulu\text_entropy\auto_test\一些有意义的结果\2026年1月边写边画\用了THUCNnews\5000个")

        series_labels = ["2000","3000","4000","5000"] # 这个是画图用的标签

        value_list_list = [] 
        # 分次load结果
        for location_single in location_list:
            self.load_jieguo(location_single+r"\process_dict.json")
            value_list = self.post_analysis.load_entropy_score(text_tags,self.process_dict)
            value_list_list.append(value_list)

        # 画图，狠狠地画图。
        self.post_analysis.huatu_histogram_mul(text_tags,value_list_list,series_labels)


if __name__ == "__main__":
    # 这个就是拟用于主要做实验的了，优化性能和断点续算，期望实现暴毙了之后点一下还能照着之前的继续算。
    flag = 2
    shishi = auto_run()
    # text_tags = ["观军","彩云","于北辰1","于北辰2","Palantir1","Palantir2","军工废话1","官八股","文艺辞藻","术语堆叠","飞机" ,"智能","文科"]  # 这个是完全体测例，但是调试阶段不需要那么完全。
    # text_tags = ["观军","于北辰1","军工废话1","术语堆叠","飞机" ,"智能","文科"]# 这个是减少了一部分的。

    # text_tags = ["飞机", "智能", "文科", "官八股","文艺辞藻","术语堆叠"] # 这个是前面一半。
    # text_tags = ["飞机", "观军", "于北辰1","于北辰2","Palantir1","Palantir2","军工废话1"]  # 这个是后面一半。
    
    text_tags = ["飞机", "智能", "文科","观军","Palantir2",
                 "官八股","文艺辞藻","术语堆叠","于北辰1","于北辰2","Palantir1","军工废话1",] # 这个是画直方图的，所以是高的在一边，低的在一边

    # 专门调试的
    # text_tags = ["于北辰1","于北辰2"]
    # text_tags = ["官八股1", "官八股2","官八股3","官八股4","官八股5"]
    # text_tags = ["官八股","军工废话1",]
    # text_tags = ["Palantir2"] 

    if flag == 0:
        # 那就是初始化，加载一段东西然后算reference数据
        
        shishi.set_reference(model="THUCNnews",N_THUCNnews = 2000 )
        # shishi.set_reference(model="SSBooks")
        shishi.reset_entropy(text_tags) # 这个也是，理论上只应该第一波开一次
        shishi.run(text_tags,model="THUCNnews",N_THUCNnews = 2000 )
    elif flag == 1:
        # 那就是直接跑
        # shishi.set_n_config(n_propositions=5,n_concepts=5)
        shishi.reset_fact_check(text_tags) # 这个只有第一波开一次，后面续算的时候别开，不然全reset完了。
        # shishi.reset_entropy(text_tags) # 这个也是，理论上只应该第一波开一次
        shishi.run(text_tags,model="SSBooks",N_THUCNnews = 4000 )
    elif flag == 2:
        # 这个是完事了后处理数据分析。
        shishi.run_post(text_tags)
    elif flag == 3:
        # 这个是重复测试的，每个tag重复多次。
        shishi.set_n_config(n_propositions=5,n_concepts=5)
        shishi.run_repeat(text_tags,repeat_times=5)