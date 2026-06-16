import zipfile
import xml.etree.ElementTree as ET
import re
import shutil
import os

# File paths
src_file = '动画剧集授权合作合同（独家）-V2-20260522法务拟定.docx'
dst_file = '动画剧集授权合作合同（独家）-V2-20260522法务拟定_已处理.docx'

# Unzip
extract_dir = 'contract_temp'
if os.path.exists(extract_dir):
    shutil.rmtree(extract_dir)
os.makedirs(extract_dir)

with zipfile.ZipFile(src_file, 'r') as z:
    z.extractall(extract_dir)

# Read and parse document.xml
doc_xml_path = os.path.join(extract_dir, 'word/document.xml')
tree = ET.parse(doc_xml_path)
root = tree.getroot()

# Define namespaces
ns = {
    'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
}

# Register namespaces for clean output
for prefix, uri in ns.items():
    ET.register_namespace(prefix, uri)

# Find all <w:t> elements and replace 【xxx】 with underscores
for t_elem in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'):
    if t_elem.text:
        original = t_elem.text
        # Replace 【...】 with underscores (keeping similar length or longer)
        def replacer(match):
            inner = match.group(1)
            # Make underscore at least as long as inner content + padding
            length = max(len(inner) + 2, 6)
            return '_' * length
        new_text = re.sub(r'【([^】]*)】', replacer, original)
        if new_text != original:
            t_elem.text = new_text
            # Add underline formatting to the parent <w:r>
            r_elem = t_elem.getparent() if hasattr(t_elem, 'getparent') else None
            if r_elem is None:
                # lxml not available, try ElementTree approach
                for parent in root.iter():
                    for child in parent:
                        if child is t_elem:
                            r_elem = parent
                            break
                    if r_elem is not None:
                        break
            if r_elem is not None and r_elem.tag == '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r':
                # Find or create <w:rPr>
                rPr = r_elem.find('w:rPr', ns)
                if rPr is None:
                    rPr = ET.Element('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr')
                    r_elem.insert(0, rPr)
                # Add underline
                u = ET.SubElement(rPr, '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}u')
                u.set('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val', 'single')

# Also handle 【】 that may span multiple runs or have nested brackets
# Second pass: handle any remaining 【 or 】 characters
for t_elem in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'):
    if t_elem.text:
        t_elem.text = t_elem.text.replace('【', '').replace('】', '')

# Write back document.xml
tree.write(doc_xml_path, xml_declaration=True, encoding='UTF-8')

# Repack docx
with zipfile.ZipFile(dst_file, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root_dir, dirs, files in os.walk(extract_dir):
        for file in files:
            file_path = os.path.join(root_dir, file)
            arc_name = os.path.relpath(file_path, extract_dir)
            zf.write(file_path, arc_name)

# Cleanup
shutil.rmtree(extract_dir)

print(f'Done. Processed file saved as: {dst_file}')
print('')
print('Completed steps:')
print('1. ✅ Removed all 【】 brackets')
print('2. ✅ Replaced 【content】 with underline spaces')
print('3. ✅ Added underline formatting to fillable fields')
print('')
print('MANUAL STEPS STILL NEEDED (per tutorial):')
print('4. ⬜ Set underline spaces to be LONG ENOUGH (分区/地址/金额等特别容易不够)')
print('5. ⬜ Add seal keywords (盖章关键字) with 宋体+白色+中文冒号:')
print('   - 甲方盖章：')
print('   - 乙方盖章：')  
print('   - 声明人（签字捺印）：')
print('   - 承诺方：')
print('   Note: Space above/below 3 lines, left/right 10 English spaces')
print('6. ⬜ Convert Word to PDF (File → Save As → PDF)')
print('7. ⬜ Open PDF in 福昕编辑器, add form fields:')
print('   - Visible: 甲方名称, 乙方名称, 身份证号, 作品名称, 分成比例, UID, etc.')
print('   - Hidden: 业务风险-隐藏域, 币种-隐藏域(=人民币)')
print('8. ⬜ Set form field names, defaults, remove borders')
print('9. ⬜ 表单 → 重置表单 → Save')
print('10. ⬜ Submit to legal for approval')
