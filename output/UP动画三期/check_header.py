import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定.docx', 'r') as z:
    header_content = z.read('word/header1.xml').decode('utf-8')
    
    # Find all text
    texts = re.findall(r'<w:t[^>]*>([^<]{1,200})</w:t>', header_content)
    print('Header texts:')
    for t in texts:
        print(f'  "{t}"')
    
    # Search for keywords
    for kw in ['编号', '甲方', '合同', 'XXX', '【', '】']:
        if kw in header_content:
            idx = header_content.find(kw)
            context = header_content[max(0,idx-100):idx+200]
            nearby = re.findall(r'<w:t[^>]*>([^<]{1,100})</w:t>', context)
            print(f'\nFound "{kw}" at position {idx}:')
            print(f'  Nearby texts: {nearby}')

print()
print('--- Processed file header ---')
with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    if 'word/header1.xml' in z.namelist():
        proc_header = z.read('word/header1.xml').decode('utf-8')
        texts = re.findall(r'<w:t[^>]*>([^<]{1,200})</w:t>', proc_header)
        print('Processed header texts:')
        for t in texts:
            print(f'  "{t}"')
    else:
        print('No header in processed file!')
