import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find all pure-underscore runs with more context
runs = re.findall(r'<w:r>.*?</w:r>', content, re.DOTALL)

for i, run in enumerate(runs):
    texts = re.findall(r'<w:t>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    
    if not full or not all(c == '_' for c in full):
        continue
    
    length = len(full)
    pos = content.find(run)
    
    # Get wider context - 2 paragraphs before and after
    # Find all paragraph boundaries
    paras = content[max(0,pos-1500):pos+1500].split('</w:p>')
    # Find which paragraph contains our run
    for p in paras:
        if run in p or run[:50] in p:
            # Extract text from this paragraph
            para_texts = re.findall(r'<w:t[^>]*>([^<]{1,300})</w:t>', p)
            para_full = ''.join(para_texts)
            if len(para_full) > 5:
                print(f'Length {length:2d}: "{para_full[:120]}"')
                break

print()
print('Fields that may need LONGER blanks (address, title, ID, etc.):')
print('- 甲方名称 / 乙方名称: need ~15-20 chars for long names')
print('- 联系地址: need ~30+ chars for full address')
print('- 身份证号: need 18 chars exact')
print('- 作品名称: need ~20+ chars for titles')
print('- 签约日期: current OK')
print('- 分成比例: current OK')
print('- 集数/时长: current OK')
print('- UID: need ~10 chars')
