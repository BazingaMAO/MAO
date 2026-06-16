import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find ALL pure underscore runs with their exact XML context
runs = re.findall(r'<w:r>.*?</w:r>', content, re.DOTALL)

for i, run in enumerate(runs):
    texts = re.findall(r'<w:t[^>]*>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    
    if not full or not all(c == '_' for c in full):
        continue
    
    # Get parent paragraph XML
    pos = content.find(run)
    para_start = content.rfind('<w:p>', max(0, pos-1000), pos)
    if para_start < 0:
        para_start = content.rfind('<w:p ', max(0, pos-1000), pos)
    para_end = content.find('</w:p>', pos)
    
    if para_start >= 0 and para_end > 0:
        para_xml = content[para_start:para_end+6]
        # Extract all text from this paragraph
        para_texts = re.findall(r'<w:t[^>]*>([^<]{1,300})</w:t>', para_xml)
        para_text = ''.join(para_texts)
        print(f'Run {i}: len={len(full):2d}, text="{para_text[:100]}"')
    else:
        print(f'Run {i}: len={len(full):2d}, NO PARAGRAPH FOUND')

print()
print('Total pure underscore runs:', sum(1 for r in runs if ''.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>', r, re.DOTALL)).strip() and all(c == '_' for c in ''.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>', r, re.DOTALL)).strip())))
