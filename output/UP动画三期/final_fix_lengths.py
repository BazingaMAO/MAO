import zipfile
import shutil
import os
import re

from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def get_parent_element(elem, tag_name):
    parent = elem.getparent()
    while parent is not None:
        if parent.tag == f'{{{W_NS}}}{tag_name}':
            return parent
        parent = parent.getparent()
    return None

def get_element_text(elem):
    texts = []
    for t in elem.iter(f'{{{W_NS}}}t'):
        if t.text:
            texts.append(t.text)
    return ''.join(texts)

def fix_specific_fields(doc_path):
    tree = ET.parse(doc_path)
    root = tree.getroot()
    
    all_r = list(root.iter(f'{{{W_NS}}}r'))
    changes = []
    
    for i, r_elem in enumerate(all_r):
        texts = list(r_elem.iter(f'{{{W_NS}}}t'))
        if not texts:
            continue
        
        run_text = ''.join(t.text or '' for t in texts).strip()
        
        if not run_text or not all(c == '_' for c in run_text):
            continue
        
        current_len = len(run_text)
        target_len = None
        reason = ''
        
        # Get contexts
        p = get_parent_element(r_elem, 'p')
        tc = get_parent_element(r_elem, 'tc')
        tr = get_parent_element(r_elem, 'tr') if tc is not None else None
        
        para_text = get_element_text(p) if p is not None else ''
        row_text = get_element_text(tr) if tr is not None else ''
        cell_text = get_element_text(tc) if tc is not None else ''
        
        combined = para_text + ' ' + row_text + ' ' + cell_text
        
        # Specific field fixes
        if '被许可方（甲方）' in combined or '以下简称' in combined and '甲方' in combined:
            if current_len < 20:
                target_len = 20
                reason = '甲方名称(正文)'
        elif '许可方（乙方）' in combined or '以下简称' in combined and '乙方' in combined:
            if current_len < 20:
                target_len = 20
                reason = '乙方名称(正文)'
        elif 'UID' in combined or 'uid' in combined.lower():
            if current_len != 12:
                target_len = 12
                reason = 'UID'
        elif '身份证号' in combined or '护照号码' in combined:
            if current_len < 20:
                target_len = 20
                reason = '身份证号'
        elif '联系电话' in combined:
            if current_len < 15:
                target_len = 15
                reason = '联系电话'
        elif '联系人' in combined:
            if current_len < 15:
                target_len = 15
                reason = '联系人'
        
        if target_len is not None:
            new_text = '_' * target_len
            for t in texts:
                t.text = new_text if t == texts[0] else ''
            changes.append(f'{reason}: {current_len} -> {target_len}')
    
    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    return changes

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_final_fix_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    doc_path = os.path.join(extract_dir, 'word/document.xml')
    changes = fix_specific_fields(doc_path)
    
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arc_name = os.path.relpath(file_path, extract_dir)
                zf.write(file_path, arc_name)
    
    shutil.rmtree(extract_dir)
    
    print('Changes made:')
    for c in changes:
        print(f'  {c}')
    if not changes:
        print('  No changes needed - all fields at correct length')
    print(f'\nDone: {dst}')

if __name__ == '__main__':
    main()
