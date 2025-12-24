# 把数据分析的统一找一个地方放一下

class post_analysis():
    def __init__(self):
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
            print("测例为“"+text_tag_single+"”, 熵值综合打分为"+str(entropy_score)+",   事实综合打分为"+str(fact_score_jieguo))
        pass