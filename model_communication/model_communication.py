import sys,os
current_path = os.path.dirname(__file__)
root_path = os.path.abspath(os.path.dirname(current_path) + os.path.sep + ".")
print(root_path)
sys.path.append(root_path)

from openai import OpenAI
from model_config import *

class ModelCommOpenAI():
    # 来个简化版的,不依赖于langchain的。突出一个防止叠床架屋出问题。
    # 纯通过openAI兼容调用，当然统计token那些就姑且是没有了。
    # 历史记录也不自带，去外面哥们操作之后传进来。
    def __init__(self, model_name='qianfan'):
        # 解耦一下，ModelCommOpenAI里面只改model_name,顶多再来个流式不流式，其他的东西都别耦合在里面，比如role之类的。
        self.model_name = model_name
        self.log_model_communication_name = r"auto_test\log"+"_"+model_name+"_"+"openAI"+".txt"
        if model_name not in MODEL_KWARGS.keys():
            raise ValueError(f"model_name {model_name} not in {MODEL_KWARGS.keys()}")
        self.model_kwargs = MODEL_KWARGS[model_name]
        
        # 直接把openAI的client初始化出来
        api_key = self.model_kwargs['api_key']
        base_url = self.model_kwargs['base_url']
        self.client = OpenAI(api_key=api_key, base_url=base_url)

    def communicate_with_model(self, message,system_promt = ""):
        self.save_txt(message)    
        response = self.client.chat.completions.create(
        model=self.model_kwargs["model"],
        messages=[
            {"role": "system", "content": system_promt},
            {"role": "user", "content": message}
            ]
        )

        jieguo = response.choices[0].message.content
        self.save_txt(jieguo)
        return jieguo
    
    def load_txt(self,file_name):
        # 单纯的读取txt文件，主要是用来读那些key的。
        with open(file_name, 'r', encoding='utf-8') as f:
            neirong = f.read()
            return neirong
        
    def save_txt(self,neirong,file_name=""):
        # 单纯的写入txt文件，主要是用来记录对话的。
        if file_name == "":
            file_name = self.log_model_communication_name
        with open(file_name, 'a', encoding='utf-8') as f:
            f.write(neirong+"\n")
        return


if __name__ == '__main__':
    flag = 0
    if flag == 0 :
        communication = ModelCommOpenAI(model_name='deepseek2')
        test_str = "你好，测试大模型 API调用是否成功，我们成功了吗？"
        ret = communication.communicate_with_model(test_str)
        print(ret)   