import zipfile
import shutil
import os
from lxml import etree as ET

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

def add_seal_keywords(doc_path):
    """Add seal keywords (甲方盖章：/乙方盖章：) to signature area"""
    tree = ET.parse(doc_path)
    root = tree.getroot()
    
    nsmap = {'w': W_NS}
    
    # Find paragraphs containing signing area
    # Look for patterns like "盖章：" or "甲方：" near end of document
    paragraphs = list(root.iter(f'{{{W_NS}}}p'))
    
    modified = 0
    
    for i, p in enumerate(paragraphs):
        para_text = ''.join(t.text or '' for t in p.iter(f'{{{W_NS}}}t'))
        
        # Check if this is a signing area paragraph
        if '盖章' in para_text and ('甲方' in para_text or '乙方' in para_text):
            print(f'Found signing paragraph {i}: "{para_text[:80]}"')
            
            # Find if already has seal keywords
            if '甲方盖章' in para_text or '乙方盖章' in para_text:
                print('  Already has seal keywords, skipping')
                continue
            
            # This paragraph likely has the signing area
            # We need to add seal keyword runs before this paragraph
            # Strategy: Add a new paragraph before this one with seal keywords
            
            # Get parent of paragraph
            parent = p.getparent()
            idx = list(parent).index(p)
            
            # Create new paragraph for seal keywords
            # Format: "甲方盖章：          乙方盖章："
            # With white text (宋体, white color)
            
            seal_para = ET.Element(f'{{{W_NS}}}p')
            
            # Paragraph properties - center alignment with spacing
            pPr = ET.SubElement(seal_para, f'{{{W_NS}}}pPr')
            
            # Add spacing before and after (3 lines worth)
            spacing = ET.SubElement(pPr, f'{{{W_NS}}}spacing')
            spacing.set(f'{{{W_NS}}}before', '720')  # ~3 lines in twips
            spacing.set(f'{{{W_NS}}}after', '720')
            
            # Add indent (10 English spaces ~ 720 twips)
            ind = ET.SubElement(pPr, f'{{{W_NS}}}ind')
            ind.set(f'{{{W_NS}}}firstLine', '0')
            ind.set(f'{{{W_NS}}}left', '1440')  # ~10 spaces
            ind.set(f'{{{W_NS}}}right', '1440')
            
            # Create run for 甲方盖章：
            run1 = ET.SubElement(seal_para, f'{{{W_NS}}}r')
            rPr1 = ET.SubElement(run1, f'{{{W_NS}}}rPr')
            
            # Font: 宋体 (SimSun)
            rFonts1 = ET.SubElement(rPr1, f'{{{W_NS}}}rFonts')
            rFonts1.set(f'{{{W_NS}}}ascii', 'SimSun')
            rFonts1.set(f'{{{W_NS}}}hAnsi', 'SimSun')
            rFonts1.set(f'{{{W_NS}}}eastAsia', 'SimSun')
            
            # Color: white
            color1 = ET.SubElement(rPr1, f'{{{W_NS}}}color')
            color1.set(f'{{{W_NS}}}val', 'FFFFFF')
            
            # No underline
            u1 = rPr1.find(f'{{{W_NS}}}u')
            if u1 is not None:
                rPr1.remove(u1)
            
            t1 = ET.SubElement(run1, f'{{{W_NS}}}t')
            t1.text = '甲方盖章：'
            
            # Add spacing between 甲方 and 乙方
            run_space = ET.SubElement(seal_para, f'{{{W_NS}}}r')
            rPr_space = ET.SubElement(run_space, f'{{{W_NS}}}rPr')
            t_space = ET.SubElement(run_space, f'{{{W_NS}}}t')
            t_space.text = '                              '  # 30 spaces for separation
            
            # Create run for 乙方盖章：
            run2 = ET.SubElement(seal_para, f'{{{W_NS}}}r')
            rPr2 = ET.SubElement(run2, f'{{{W_NS}}}rPr')
            
            # Font: 宋体
            rFonts2 = ET.SubElement(rPr2, f'{{{W_NS}}}rFonts')
            rFonts2.set(f'{{{W_NS}}}ascii', 'SimSun')
            rFonts2.set(f'{{{W_NS}}}hAnsi', 'SimSun')
            rFonts2.set(f'{{{W_NS}}}eastAsia', 'SimSun')
            
            # Color: white
            color2 = ET.SubElement(rPr2, f'{{{W_NS}}}color')
            color2.set(f'{{{W_NS}}}val', 'FFFFFF')
            
            # No underline
            u2 = rPr2.find(f'{{{W_NS}}}u')
            if u2 is not None:
                rPr2.remove(u2)
            
            t2 = ET.SubElement(run2, f'{{{W_NS}}}t')
            t2.text = '乙方盖章：'
            
            # Insert before the current paragraph
            parent.insert(idx, seal_para)
            modified += 1
            print('  Added seal keywords paragraph')
            
            # Also add empty paragraphs for spacing (3 lines above and below)
            # Add 3 empty paragraphs BEFORE
            for _ in range(3):
                empty_p = ET.Element(f'{{{W_NS}}}p')
                empty_pPr = ET.SubElement(empty_p, f'{{{W_NS}}}pPr')
                empty_spacing = ET.SubElement(empty_pPr, f'{{{W_NS}}}spacing')
                empty_spacing.set(f'{{{W_NS}}}before', '0')
                empty_spacing.set(f'{{{W_NS}}}after', '0')
                empty_r = ET.SubElement(empty_p, f'{{{W_NS}}}r')
                empty_t = ET.SubElement(empty_r, f'{{{W_NS}}}t')
                parent.insert(idx, empty_p)
            
            # Add 3 empty paragraphs AFTER the seal paragraph
            seal_idx = list(parent).index(seal_para)
            for _ in range(3):
                empty_p = ET.Element(f'{{{W_NS}}}p')
                empty_pPr = ET.SubElement(empty_p, f'{{{W_NS}}}pPr')
                empty_spacing = ET.SubElement(empty_pPr, f'{{{W_NS}}}spacing')
                empty_spacing.set(f'{{{W_NS}}}before', '0')
                empty_spacing.set(f'{{{W_NS}}}after', '0')
                empty_r = ET.SubElement(empty_p, f'{{{W_NS}}}r')
                empty_t = ET.SubElement(empty_r, f'{{{W_NS}}}t')
                parent.insert(seal_idx + 1, empty_p)
    
    # Also handle attachment signature areas
    for i, p in enumerate(paragraphs):
        para_text = ''.join(t.text or '' for t in p.iter(f'{{{W_NS}}}t'))
        
        # Check for attachment signature areas
        if '声明人' in para_text and ('签字' in para_text or '捺印' in para_text):
            if '声明人盖章' in para_text or '声明人签字盖章' in para_text:
                continue
                
            print(f'Found attachment signature {i}: "{para_text[:60]}"')
            
            parent = p.getparent()
            idx = list(parent).index(p)
            
            # Add seal keyword paragraph before
            seal_para = ET.Element(f'{{{W_NS}}}p')
            pPr = ET.SubElement(seal_para, f'{{{W_NS}}}pPr')
            spacing = ET.SubElement(pPr, f'{{{W_NS}}}spacing')
            spacing.set(f'{{{W_NS}}}before', '360')
            spacing.set(f'{{{W_NS}}}after', '360')
            
            run = ET.SubElement(seal_para, f'{{{W_NS}}}r')
            rPr = ET.SubElement(run, f'{{{W_NS}}}rPr')
            rFonts = ET.SubElement(rPr, f'{{{W_NS}}}rFonts')
            rFonts.set(f'{{{W_NS}}}ascii', 'SimSun')
            rFonts.set(f'{{{W_NS}}}hAnsi', 'SimSun')
            rFonts.set(f'{{{W_NS}}}eastAsia', 'SimSun')
            color = ET.SubElement(rPr, f'{{{W_NS}}}color')
            color.set(f'{{{W_NS}}}val', 'FFFFFF')
            
            t = ET.SubElement(run, f'{{{W_NS}}}t')
            t.text = '声明人盖章：'
            
            parent.insert(idx, seal_para)
            modified += 1
            print('  Added 声明人盖章 keyword')
    
    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    return modified

def main():
    src = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    dst = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'
    
    extract_dir = 'contract_seal_temp'
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir)
    
    with zipfile.ZipFile(src, 'r') as z:
        z.extractall(extract_dir)
    
    doc_path = os.path.join(extract_dir, 'word/document.xml')
    modified = add_seal_keywords(doc_path)
    
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root_dir, dirs, files in os.walk(extract_dir):
            for file in files:
                file_path = os.path.join(root_dir, file)
                arc_name = os.path.relpath(file_path, extract_dir)
                zf.write(file_path, arc_name)
    
    shutil.rmtree(extract_dir)
    
    print(f'\nDone. Modified {modified} signing areas.')
    print(f'File saved: {dst}')

if __name__ == '__main__':
    main()
