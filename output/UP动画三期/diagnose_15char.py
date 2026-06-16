import zipfile
import re

with zipfile.ZipFile('动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx', 'r') as z:
    content = z.read('word/document.xml').decode('utf-8')

# Find all pure underscore runs and show those still at 15 chars
runs = re.findall(r'<w:r>.*?</w:r>', content, re.DOTALL)

for i, run in enumerate(runs):
    texts = re.findall(r'<w:t[^>]*>(.*?)</w:t>', run, re.DOTALL)
    full = ''.join(texts).strip()
    
    if not full or not all(c == '_' for c in full):
        continue
    
    if len(full) != 15:
        continue
    
    pos = content.find(run)
    
    # Try to find table row context
    tr_start = content.rfind('<w:tr>', max(0, pos-2000), pos)
    tr_end = content.find('</w:tr>', pos)
    
    if tr_start >= 0 and tr_end > 0:
        tr_xml = content[tr_start:tr_end+7]
        # Extract all text from this row
        row_texts = re.findall(r'<w:t[^>]*>([^<]{1,100})</w:t>', tr_xml)
        print(f'Run {i}: len={len(full)}, ROW texts: {row_texts}')
    else:
        # Try paragraph context
        para_start = content.rfind('<w:p>', max(0, pos-1000), pos)
        if para_start < 0:
            para_start = content.rfind('<w:p ', max(0, pos-1000), pos)
        para_end = content.find('</w:p>', pos)
        if para_start >= 0 and para_end > 0:
            para_xml = content[para_start:para_end+6]
            para_texts = re.findall(r'<w:t[^>]*>([^<]{1,200})</w:t>', para_xml)
            print(f'Run {i}: len={len(full)}, PARA texts: {para_texts}')
        else:
            print(f'Run {i}: len={len(full)}, NO CONTEXT')
