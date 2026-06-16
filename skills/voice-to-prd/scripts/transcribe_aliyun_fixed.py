#!/usr/bin/env python3
import sys
import os
import requests
import time
import hmac
import hashlib
import base64
from urllib.parse import quote, quote_plus

APPKEY = os.environ.get('ALIYUN_APPKEY')
ACCESS_KEY_ID = os.environ.get('ALIYUN_ACCESS_KEY_ID')
ACCESS_KEY_SECRET = os.environ.get('ALIYUN_ACCESS_KEY_SECRET')

def get_token():
    url = "https://nls-meta.cn-shanghai.aliyuncs.com/"
    timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    nonce = str(int(time.time() * 1000))
    
    # 构造查询参数（按字母序）
    params = {
        "AccessKeyId": ACCESS_KEY_ID,
        "Action": "CreateToken",
        "Format": "JSON",
        "SignatureMethod": "HMAC-SHA1",
        "SignatureNonce": nonce,
        "SignatureVersion": "1.0",
        "Timestamp": timestamp,
        "Version": "2019-02-28"
    }
    
    # 构造待签名字符串
    sorted_params = sorted(params.items())
    canonice='')}" for k, v in sorted_params])
    string_to_sign = f"GET&%2F&{quote(canonical_query, safe='')}"
    
    # 计算签名
    key = f"{ACCESS_KEY_SECRET}&"
    signature = base64.b64encode(
        hmac.new(key.encode(), string_to_sign.encode(), hashlib.sha1).digest()
    ).decode()
    
    params["Signature"] = signature
    
    resp = requests.get(url, params=params)
    result = resp.json()
    
    if "Token" in result:
        return result["Token"]["Id"]
    else:
        print(f"获取Token失败: {result}")
        sys.exit(1)

def transcribe(audio_file):
    token = get_token()
    
    with open(audio_file, 'rb') as f:
        audio_data = f.read()
    
    url = "https://nls-gateway-cn-shanghai.aliyuncs.com/stream/v1/FlashRecognizer"
    headers = {
        "X-NLS-Token": token,
        "Content-type": "application/octet-stream",
        "Content-Length": str(len(audio_data))
    }
    params = {
        "appkey": APPKEY,
        "format": "ogg",
        "sample_rate": 16000
    }
    
    post(url, headers=headers, params=params, data=audio_data)
    result = resp.json()
    
    print(f"API响应: {result}")
    
    if "flash_result" in result and "sentences" in result["flash_result"]:
        return result["flash_result"]["sentences"][0].get("text", "")
    elif "result" in result:
        return result["result"]
    else:
        return f"识别失败: {result}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 transcribe_aliyun_fixed.py <audio_file>")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    text = transcribe(audio_file)
    print(f"\n识别结果: {text}")
