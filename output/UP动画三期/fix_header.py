import zipfile
import shutil
import os
import re

from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def fix_header(header_path):
    """Fix header1.xml: replace 【XXX】 with spaces + underline"""
    tree = ET.parse(header_path)
    root = tree.getroot()
    
    all_r = list(root.iter(f'{{{W_NS}}}r'))
    modified = 0
    
    for r_elem in all_r:
        texts = list(r_elem.iter(f'{{{W_NS}}}t'))
        if not texts:
            continue
        
        run_text = ''.join(t.text or '' for t in texts)
        
        # Check if this run contains brackets
        if '【' not in run_text and '】' not in run_text:
            continue
        
        # Replace 【XXX】 with spaces
        new_text = run_text.replace('【', '').replace('】', '')
        new_text = new_text.replace('XXX', '')
        
        # If the run now only contains spaces (was a fillable blank)
        stripped = new_text.strip()
        if stripped == '' or all(c == ' ' for c in stripped):
            # Make it longer (target 15 chars for 合同编号)
            target_len = 15
            new_text = ' ' * target_len
            
            # Add underline formatting
            rPr = r_elem.find(f'{{{W_NS}}}rPr')
            if rPr is None:
                rPr = ET.SubElement(r_elem, f'{{{W_NS}}}rPr')
            u = rPr.find(f'{{{W_NS}}}u')
            if u is None:
                u = ET.SubElement(rPr, f'{{{W_NS}}}u')
                u.set(f'{{{W_NS}}}val', 'single')
        
        # Update text elements
        if texts:
            texts[0].text = new_text
            for t in texts[1:]:
                t.text = ''
        
        modified += 1
    
    tree.write(header_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    return modified

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_header_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    header_path = os.path.join(extract_dir, 'word/header1.xml')
    modified = fix_header(header_path)
    
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arc_name = os.path.relpath(file_path, extract_dir)
                zf.write(file_path, arc_name)
    
    shutil.rmtree(extract_dir)
    
    print(f'Fixed {modified} runs in header')
    print(f'Done: {dst}')

if __name__ == '__main__':
    main()
