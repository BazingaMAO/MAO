import zipfile
import shutil
import os
from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def get_parent_element(elem, tag_name):
    parent = elem.getparent()
    while parent is not None:
        if parent.tag == f'{{{W_NS}}}{tag_name}':
            return parent
        parent = parent.getparent()
    return None

def fix_header_v2(header_path):
    """Fix header1.xml: replace 【XXX】 with spaces + underline"""
    tree = ET.parse(header_path)
    root = tree.getroot()
    
    # Find all paragraphs in header
    all_p = list(root.iter(f'{{{W_NS}}}p'))
    
    modified = 0
    
    for p in all_p:
        all_r = list(p.iter(f'{{{W_NS}}}r'))
        
        # Find runs that contain 【, 】, or XXX
        bracket_runs = []
        xxx_run = None
        
        for i, r in enumerate(all_r):
            texts = list(r.iter(f'{{{W_NS}}}t'))
            run_text = ''.join(t.text or '' for t in texts)
            
            if '【' in run_text or '】' in run_text:
                bracket_runs.append((i, r))
            if 'XXX' in run_text:
                xxx_run = (i, r)
        
        if not bracket_runs and xxx_run is None:
            continue
        
        # Find the runs to remove/clear
        runs_to_clear = []
        if xxx_run:
            runs_to_clear.append(xxx_run[1])
        for idx, r in bracket_runs:
            runs_to_clear.append(r)
        
        # Clear these runs (set text to empty or space)
        for r in runs_to_clear:
            texts = list(r.iter(f'{{{W_NS}}}t'))
            for t in texts:
                t.text = ''
            # Remove underline from bracket/XXX runs
            rPr = r.find(f'{{{W_NS}}}rPr')
            if rPr is not None:
                u = rPr.find(f'{{{W_NS}}}u')
                if u is not None:
                    rPr.remove(u)
        
        # Create a new run with spaces and underline for the blank
        # Find position to insert - after the first bracket run or before it
        if bracket_runs:
            first_idx = bracket_runs[0][0]
            # Insert before the first bracket run
            new_r = ET.Element(f'{{{W_NS}}}r')
            
            # Add rPr with underline
            rPr = ET.SubElement(new_r, f'{{{W_NS}}}rPr')
            u = ET.SubElement(rPr, f'{{{W_NS}}}u')
            u.set(f'{{{W_NS}}}val', 'single')
            
            # Add text - spaces
            new_t = ET.SubElement(new_r, f'{{{W_NS}}}t')
            new_t.text = ' ' * 15  # 15 spaces for 合同编号
            new_t.set(f'{{{W_NS}}}space', 'preserve')
            
            p.insert(first_idx, new_r)
            modified += 1
    
    tree.write(header_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    return modified

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_header_v2_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    header_path = os.path.join(extract_dir, 'word/header1.xml')
    modified = fix_header_v2(header_path)
    
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arc_name = os.path.relpath(file_path, extract_dir)
                zf.write(file_path, arc_name)
    
    shutil.rmtree(extract_dir)
    
    print(f'Fixed header: {modified} blank fields added')
    print(f'Done: {dst}')

if __name__ == '__main__':
    main()
