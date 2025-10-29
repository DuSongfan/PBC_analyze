LLM_CONFIG = {
    'ali-deepseek-v3': {    # 可用
        'base_url': "https://dashscope.aliyuncs.com/compatible-mode/v1",
        'api_key': "sk-bd2dae0bed6741ed9622f66ad93b6cf8",  # 公司专用KEY
        'model': "deepseek-v3"
    },
}

CURRENT_LLM_CONFIG = LLM_CONFIG['ali-deepseek-v3']  

# 调用JAVA API的环境配置，多环境
JAVA_HOST_CONFIG = {
    'dev': 'http://10.1.42.81:9010',
    'pro': 'http://10.9.240.6:9010'
}