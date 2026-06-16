const fs = require('fs');
const path = require('path');

const baseDir = '/Users/mao/.openclaw/workspace/output/AI动画创作中心-二期';

// 二期文件列表
const files = [
  'AI_creator_B_audit_v2.html',
  'AI_creator_B_bill.html',
  'AI_creator_B_creator.html',
  'AI_creator_C_apply.html',
  'AI_creator_C_list.html',
  'AI_creator_landing.html',
  'AI_creator_qualification.html',
  'AI_creator_settlement.html',
];

const globalReplacements = [
  { from: /background:\s*#00b5e5;\s*color:\s*white;/g, to: 'background: #00A1D6; color: white;' },
  { from: /background:\s*#00a1d6;?/g, to: 'background: #00B5E5;' },
  { from: /background:\s*#ccc;\s*cursor:\s*not-allowed;/g, to: 'background: #F4F4F4; border: 1px solid #E7E7E7; color: #C0C0C0; cursor: not-allowed;' },
  { from: /background:\s*white;\s*color:\s*#666;\s*border:\s*1px\s+solid\s+#d9d9d9;/g, to: 'background: #E7E7E7; color: #505050;' },
  { from: /background:\s*white;\s*color:\s*#666;\s*border:\s*1px\s+solid\s+#e0e0e0;/g, to: 'background: #E7E7E7; color: #505050;' },
  { from: /border-color:\s*#00b5e5;\s*color:\s*#00b5e5;/g, to: 'background: #F4F4F4;' },
];

files.forEach(filename => {
  const file = path.join(baseDir, filename);
  let content = fs.readFileSync(file, 'utf8');
  let modified = false;

  globalReplacements.forEach(rule => {
    if (content.match(rule.from)) {
      content = content.replace(rule.from, rule.to);
      modified = true;
    }
  });

  // 额外修复
  content = content.replace(
    /background:\s*white;\s*color:\s*#00b5e5;\s*border:\s*1px\s+solid\s*#00b5e5;/g,
    'background: white; color: #00A1D6; border: 1px solid #00A1D6;'
  );

  content = content.replace(
    /background:\s*#f5f5f5;\s*color:\s*#666;/g,
    'background: #E7E7E7; color: #505050;'
  );

  content = content.replace(
    /background:\s*#e8e8e8;/g,
    'background: #F4F4F4;'
  );

  // landing 页面特殊按钮
  content = content.replace(
    /border:\s*1px\s+solid\s*#e0e0e0;\s*background:\s*white;\s*border-radius:\s*8px;\s*font-size:\s*15px;\s*color:\s*#666;/g,
    'border: none; background: #E7E7E7; border-radius: 8px; font-size: 15px; color: #505050;'
  );

  content = content.replace(
    /background:\s*#00b5e5;\s*border:\s*none;\s*border-radius:\s*8px;\s*font-size:\s*15px;\s*color:\s*white;/g,
    'background: #00A1D6; border: none; border-radius: 8px; font-size: 15px; color: white;'
  );

  fs.writeFileSync(file, content, 'utf8');
  console.log(modified ? '✅' : '⏭️', filename);
});

console.log('\nDone!');
