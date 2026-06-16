import zipfile
import shutil
import os
import re

from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def is_inside_table_cell(elem):
    parent = elem.getparent()
    while parent is not None:
        if parent.tag == f'{{{W_NS}}}tc':
            return True
        parent = parent.getparent()
    return False

def process_remaining_brackets(doc_path):
    """Remove any remaining 【】 brackets and fix table underlines"""
    tree = ET.parse(doc_path)
    root = tree.getroot()
    
    # Step 1: Remove remaining 【 and 】 characters
    removed_brackets = 0
    for t_elem in root.iter(f'{{{W_NS}}}t'):
        if t_elem.text:
            original = t_elem.text
            new_text = original.replace('【', '').replace('】', '')
            if new_text != original:
                t_elem.text = new_text
                removed_brackets += 1
    
    # Step 2: Remove underline from table cells
    table_u_removed = 0
    for r_elem in root.iter(f'{{{W_NS}}}r'):
        rPr = r_elem.find(f'{{{W_NS}}}rPr')
        if rPr is None:
            continue
        
        u = rPr.find(f'{{{W_NS}}}u')
        if u is None:
            continue
        
        # Check if inside table cell
        if is_inside_table_cell(r_elem):
            rPr.remove(u)
            table_u_removed += 1
    
    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    print(f'Remaining brackets removed: {removed_brackets}')
    print(f'Table underlines removed: {table_u_removed}')

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_fix_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    doc_path = os.path.join(extract_dir, 'word/document.xml')
    process_remaining_brackets(doc_path)
    
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arc_name = os.path.relpath(file_path, extract_dir)
                zf.write(file_path, arc_name)
    
    shutil.rmtree(extract_dir)
    print(f'Done: {dst}')

if __name__ == '__main__':
    main()
