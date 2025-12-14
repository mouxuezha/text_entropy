import os

MODEL_KWARGS = {
    'zhipu': {
        'model': 'glm-4.5', # glm-4.5 或者glm-4
        'temperature': 0.1
    },
    'qianfan': {
        'model': 'ERNIE-3.5-128K', # 'ERNIE-Bot-turbo', # Qianfan-Chinese-Llama-2-7B，'ERNIE-3.5-8K'
        'temperature': 0.1
    },
    'moon': {
        'model': 'moonshot-v1-32k', # moonshot-v1-8k, moonshot-v1-128k
        'base_url': 'https://api.moonshot.cn/v1',
        'moonshot_api_key': os.getenv('MOONSHOT_API_KEY'),
        'temperature': 0.1
    },
    'qwen': {
        'model': 'qwen-turbo', # qwen-vl-v1 - qwen-vl-chat-v1 - qwen-audio-turbo - qwen-vl-plus - qwen-vl-max
        'top_p': 0.1
    },
    'baichuan': {
        'model': 'Baichuan2-Turbo-192K', # Baichuan2-Turbo
        'temperature': 0.1
    },
    'ollama': {
        'model': 'qwen72b',
        'base_url': 'http://192.168.1.213:11434/v1/',
        'api_key': 'ollama'
    },    
    "deepseek": {
        'model': 'deepseek-chat',
        # 'model': 'deepseek-reasoner',
        'base_url': 'https://api.deepseek.com',
        'api_key': os.getenv('DEEPSEEK_API_KEY')      
    },
    "deepseek2": {
        # 'model': 'deepseek-ai/DeepSeek-V3',
        # 'model': 'Pro/deepseek-ai/DeepSeek-R1',
        'model': 'deepseek-ai/DeepSeek-R1',
        'base_url': 'https://api.siliconflow.cn/v1',
        'api_key': os.getenv('SILLICON_API_KEY')      
    },
    "qianwen": {
        'model': 'qwq-32b',
        'base_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
        'api_key': os.getenv('QIANWEN_API_KEY'),
        'stream': True      
    },
    "qianwen2": {
        'model': 'Qwen/QwQ-32B',
        'base_url': 'https://api.siliconflow.cn/v1',
        'api_key': os.getenv('SILLICON_API_KEY')  
    },
    "qianwen_search":
    {
        'model': 'qwen-plus',
        'base_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
        'api_key': os.getenv('QIANWEN_API_KEY')
    },  
    "local": {
        'model': "deepseek-r1:14b",
        'base_url': 'http://192.168.1.213:11439/v1/',
        'api_key': 'ollama'
    }  
}
