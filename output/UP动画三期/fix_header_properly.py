import zipfile
import shutil
import os
from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def fix_header_properly(header_path):
    """Fix header by removing empty runs and keeping only one blank"""
    tree = ET.parse(header_path)
    root = tree.getroot()
    
    all_p = list(root.iter(f'{{{W_NS}}}p'))
    
    for p in all_p:
        runs = list(p.iter(f'{{{W_NS}}}r'))
        
        blank_runs = []
        for r in runs:
            rPr = r.find(f'{{{W_NS}}}rPr')
            has_u = rPr is not None and rPr.find(f'{{{W_NS}}}u') is not None
            
            texts = list(r.iter(f'{{{W_NS}}}t'))
            run_text = ''.join(t.text or '' for t in texts)
            is_blank = run_text and all(c == ' ' for c in run_text)
            
            if has_u and is_blank:
                blank_runs.append(r)
        
        # Remove all but the first blank run
        if len(blank_runs) > 1:
            for r in blank_runs[1:]:
                if r in p:
                    p.remove(r)
        
        # Remove empty runs
        runs_after = list(p.iter(f'{{{W_NS}}}r'))
        for r in runs_after:
            texts = list(r.iter(f'{{{W_NS}}}t'))
            run_text = ''.join(t.text or '' for t in texts)
            
            rPr = r.find(f'{{{W_NS}}}rPr')
            has_u = rPr is not None and rPr.find(f'{{{W_NS}}}u') is not None
            
            if (not run_text or run_text.strip() == '') and not has_u:
                if r in p:
                    p.remove(r)
    
    tree.write(header_path, xml_declaration=True, encoding='UTF-8', standalone=True)

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_header_fix_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    header_path = os.path.join(extract_dir, 'word/header1.xml')
    fix_header_properly(header_path)
    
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
