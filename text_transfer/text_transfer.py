# 该删除的删除，防止变成屎山。这里面这个应该是最简的了
import os.path
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import json

class text_transfer(object):
    def __init__(self) -> None:
        pass
 
    def find_all_str(self, text:str, sub_str:str):
        index_list = [] 
        index = text.find(sub_str)
        while index != -1:
            index_list.append(index)
            index = text.find(sub_str, index + 1)
        
        return index_list
    
    def cut_from_str(self, text:str, str_qian:str, str_hou:str,model ="normal"):
        # 需要把数字从字符串中抠出来
        # 先找到数字的起始位置
        index_qian = text.find(str_qian)
        sub_str = text[index_qian+len(str_qian):]
        if model == "normal":
            index_hou = sub_str.find(str_hou)
        elif model == "json":
            index_hou = sub_str.rfind(str_hou)
        elif model == "infinite":
            # 这个是没有后str，直接一波切到最后
            index_hou = len(sub_str)
        # index_hou = text.find(str_hou)
        number_str = sub_str[0:index_hou]
        # number_float = float(number_str)
        return number_str
    
    def get_json_from_str(self, input_str:str):
        # 切出来，然后转成JSON，转不成就报错。反正是实验代码，要什么稳定性，该报错报错就是了。
        json_str = self.cut_from_str(input_str, "{", "}",model="json")
        json_str = self.del_note_from_str(json_str)
        json_str = "{" + json_str + "}"
        try:
            json_jieguo = json.loads(json_str)
        except:
            print("text_transfer: json_str is not a valid json, please check the input_str")
            json_jieguo = {} 
        return json_jieguo
    
    def get_json_list_from_str(self,input_str:str):
        # 这个针对的是给过来的是一个Listp[dict]的情况。
        json_str = self.cut_from_str(input_str, "[", "]",model="json")
        # 字符串先切出来。有现成的东西可以用，直接用。
        json_str = self.del_note_from_str(json_str) # 现在大模型输出质量上升了，这个其实不处理也没啥特别的关系了。
        json_str = "[" + json_str + "]"        
        try:
            json_jieguo = json.loads(json_str)
        except:
            print("text_transfer: json_list_str is invalid, please check the input_str")
            json_jieguo = []
        return json_jieguo
    
    def del_note_from_str(self, input_str:str):
        str_qian = "//"
        str_hou = "\n"

        str_qianhou_list = [] 
        str_qianhou_list.append(["//","\n"])
        str_qianhou_list.append(["（","）"])
        str_qianhou_list.append(["(",")"])
        
        output_str = input_str
        for str_qianhou in str_qianhou_list:
            str_qian = str_qianhou[0]
            str_hou = str_qianhou[1]
        
            while(str_qian in output_str):
                index_qian = output_str.find(str_qian)
                sub_str = output_str[index_qian:]
                index_hou = sub_str.find(str_hou)
                sub_str2 = sub_str[0:index_hou]
                output_str = output_str.replace(sub_str2, "") # 也行吧，AI给出来的这个写法比我想的似乎还舒服一些。

        return output_str
    
    def clean_the_str(self, input_str:str):
        # 这个是清理字符串的，把一些没用的符号去掉.
        clean_list = ["**","//"]
        for clean_str in clean_list:
            while clean_str in input_str:
                input_str = input_str.replace(clean_str,"")

        # 然后特殊处理。
        while "\n\n" in input_str:  
            input_str = input_str.replace("\n\n","\n")

        # 然后继续特殊处理，把json切走。
        if "json" in input_str:
            # 那就是说里面有怪东西
            index_qian = input_str.find("json")
            sub_str = input_str[index_qian:]
            if "```" in sub_str:
                index_hou = sub_str.rfind("```")
            else:
                index_hou = sub_str.find("}")
            
            input_str = input_str.replace(sub_str[0:index_hou+1],"")

        return input_str
    
    def clean_the_str2(self,input_str:str):
        # 为了防止影响别的地方的json识别，把输入的字符串里面的会影响的东西都弄走。
        clean_list = ["json","```","``","`","{","}","\n","\\n"," ","    "]
        for clean_str in clean_list:
            while clean_str in input_str:
                input_str = input_str.replace(clean_str,"")
        
        # 然后保险起见把英文标点符号都弄成中文的。
        input_str = input_str.replace("\"","“")
        input_str = input_str.replace(":","：")
        input_str = input_str.replace(",","，")
        input_str = input_str.replace("(","（")
        input_str = input_str.replace(")","）")
        input_str = input_str.replace("[","（")
        input_str = input_str.replace("]","）")

        return input_str

    def get_str_from_json(self, json_jieguo:dict):
        # 把json转成字符串
        # 直接转效果不好，还是阳间一点比较好
        # json_str = json.dumps(json_jieguo)
        json_str = ""
        for key in json_jieguo:
            json_str += key+":"
            for key2 in json_jieguo[key]:
                json_str += "“"+key2 + "”：“"+str(json_jieguo[key][key2]) + "”,"
            json_str += "\n"
        return json_str
    
    def get_str_from_json2(self,json_jieguo:dict):
        # 这个是一层的，丑嘛丑一点
        json_str = ""
        for key in json_jieguo:
            json_str += key + ":"
            json_str += str(json_jieguo[key])
            json_str += "，"
        json_str = json_str[:-1]
        json_str += "。"
        return json_str

    def str_squeeze(self,str_input,len_max=300):
        # 这个就是如果字符串太多了就把中间部分略去，搞成显示出来不那么抽象的效果。
        flag = 1
        if flag==0:
            # 这个是选择开不开压缩功能了。直接在这里关比到处找引用来得快。
        
            len_qian = int(len_max*2/3) 
            len_hou = int(len_max*1/3)
            
            # 先前处理一下
            str_input = self.clean_the_str2(str_input)
            zishu = len(str_input)

            if zishu > len_max:
                # 那就启动压缩。
                
                str_qian = str_input[0:len_qian]
                str_hou = str_input[zishu-len_hou:-1]
                str_zhongjian = "……【过长显示已折叠】……"
                str_output = str_qian + str_zhongjian + str_hou
            else:
                str_output = str_input
        elif flag ==1:
            # 如果超过了就直接覆盖掉。
            zishu = len(str_input)
            len_qian=150
            len_hou=150
            if zishu > 9990:
                # 那就是超过太多了，那就直接覆盖了。
                str_qian = str_input[0:len_qian]
                str_hou = str_input[zishu-len_hou:-1]
                str_zhongjian = "……【过长显示已折叠】……"
                str_output = str_qian + str_zhongjian + str_hou
            else:
                str_output = str_input
        else:
            str_output = str_input
        
        return str_output
    

if __name__ == "__main__":
    # 测试一下
    shishi = text_transfer()
    # commands = shishi.text_to_commands(text_demo)
    # shishi.get_num_commands()
    # shishi.get_json_from_str(text_DeLLMa_state2)
    shishi_str = shishi.str_squeeze("烫烫烫锟斤拷")
    # shishi_str = shishi.clean_the_str2(text_DeLLMa_state2)
    print(shishi_str)
    pass 