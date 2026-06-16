#!/usr/bin/env python3
import sys
import os
import json
import requests
import time
import hmac
import hashlib
import base64
from urllib.parse import quote

APPKEY = os.environ.get('ALIYUN_APPKEY')
ACCESS_KEY_ID = os.environ.get('ALIYUN_ACCESS_KEY_ID')
ACCESS_KEY_SECRET = os.environ.get('ALIYUN_ACCESS_KEY_SECRET')

def get_token():
    url = "https://nls-meta.cn-shanghai.aliyuncs.com"
    params = {
        "Action": "CreateToken",
        "Version": "2019-02-28",
        "AccessKeyId": ACCESS_KEY_ID,
        "Format": "JSON",
        "SignatureMethod": "HMAC-SHA1",
        "Timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "SignatureVersion": "1.0",
        "SignatureNonce": str(int(time.time() * 1000))
    }
    
    sorted_params = sorted(params.items())
    query_string = "&".join([f"{quote(k, safe='')}={quote}" for k, v in sorted_params])
    
    string_to_sign = f"GET&%2F&{quote(query_string, safe='')}"
    key = f"{ACCESS_KEY_SECRET}&"
    signature = base64.b64encode(
        hmac.new(key.encode(), string_to_sign.encode(), hashlib.sha1).digest()
    ).decode()
    
    params["Signature"] = signature
    
    resp = requests.get(url, params=params)
    result = resp.json()
    return result["Token"]["Id"]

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
    
    resp = requests.post(url, headers=headers, params=params, data=audio_data)
    result = resp.json()
    
    if "flash_result" in result:
        return result["flash_result"]["sentences"][0]["text"]
    else:
        return f"识别失败: {result}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 transcribe_aliyun.py <audio_file>")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    text = transcribe(audio_file)
    print(text)
