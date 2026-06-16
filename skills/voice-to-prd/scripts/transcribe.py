#!/usr/bin/env python3
import sys, os, json, requests
from aliyunsdkcore.client import AcsClient
from aliyunsdkcore.request import CommonRequest

AK = os.environ['ALIYUN_ACCESS_KEY_ID']
SECRET = os.environ['ALIYUN_ACCESS_KEY_SECRET']
APPKEY = os.environ['ALIYUN_APPKEY']

# 获取Token
client = AcsClient(AK, SECRET, 'cn-shanghai')
req = CommonRequest()
req.set_accept_format('json')
req.set_domain('nls-meta.cn-shanghai.aliyuncs.com')
req.set_method('POST')
req.set_protocol_type('https')
req.set_version('2019-02-28')
req.set_action_name('CreateToken')
token = json.loads(client.do_action_with_exception(req))['Token']['Id']

# 读取音频
with open(sys.argv[1], 'rb') as f:
    audio = f.read()

# 识别
url = "https://nls-gateway-cn-shanghai.aliyuncs.com/stream/v1/FlashRecognizer"
resp = requests.post(url, 
    headers={"X-NLS-Token": token, "Con/octet-stream", "Content-Length": str(len(audio))},
    params={"appkey": APPKEY, "format": "ogg", "sample_rate": 16000},
    data=audio)

result = resp.json()
print(result.get('flash_result', {}).get('sentences', [{}])[0].get('text', '识别失败'))
