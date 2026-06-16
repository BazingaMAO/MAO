import zipfile
import shutil
import os
from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def is_inside_table_cell(elem):
    parent = elem.getparent()
    while parent is not None:
        if parent.tag == f'{{{W_NS}}}tc':
            return True
        parent = parent.getparent()
    return False

def fix_underscores_to_spaces(doc_path):
    """Replace underscore characters with spaces in fillable blanks"""
    tree = ET.parse(doc_path)
    root = tree.getroot()
    
    all_r = list(root.iter(f'{{{W_NS}}}r'))
    modified = 0
    
    for r_elem in all_r:
        texts = list(r_elem.iter(f'{{{W_NS}}}t'))
        if not texts:
            continue
        
        run_text = ''.join(t.text or '' for t in texts)
        
        # Only process runs that contain ONLY underscores (fillable blanks)
        if not run_text or not all(c == '_' for c in run_text):
            continue
        
        # Replace underscores with spaces, keeping the same length
        # But preserve underline formatting
        new_text = ' ' * len(run_text)
        
        for t in texts:
            t.text = new_text if t == texts[0] else ''
        
        # Ensure underline formatting exists (for non-table cells)
        if not is_inside_table_cell(r_elem):
            rPr = r_elem.find(f'{{{W_NS}}}rPr')
            if rPr is None:
                rPr = ET.SubElement(r_elem, f'{{{W_NS}}}rPr')
            u = rPr.find(f'{{{W_NS}}}u')
            if u is None:
                u = ET.SubElement(rPr, f'{{{W_NS}}}u')
                u.set(f'{{{W_NS}}}val', 'single')
        
        modified += 1
    
    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    return modified

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_fix_us_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    doc_path = os.path.join(extract_dir, 'word/document.xml')
    modified = fix_underscores_to_spaces(doc_path)
    
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arc_name = os.path.relpath(file_path, extract_dir)
                zf.write(file_path, arc_name)
    
    shutil.rmtree(extract_dir)
    
    print(f'Fixed {modified} blank fields:')
    print('  - Replaced underscore characters (_) with spaces')
    print('  - Kept underline formatting for non-table fields')
    print('  - Table fields remain without underline')
    print(f'\nDone: {dst}')

if __name__ == '__main__':
    main()
