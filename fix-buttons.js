const fs = require('fs');
const path = require('path');

// 按钮规范 - 按文件分组处理
const files = [
  // dist_html
  '/Users/mao/.openclaw/workspace/AI_creator_publish/dist_html/AI_creator_B_audit_v2.html',
  '/Users/mao/.openclaw/workspace/AI_creator_publish/dist_html/AI_creator_B_bill.html',
  '/Users/mao/.openclaw/workspace/AI_creator_publish/dist_html/AI_creator_B_creator.html',
  '/Users/mao/.openclaw/workspace/AI_creator_publish/dist_html/AI_creator_C_apply.html',
  '/Users/mao/.openclaw/workspace/AI_creator_publish/dist_html/AI_creator_C_list.html',
  '/Users/mao/.openclaw/workspace/AI_creator_publish/dist_html/AI_creator_landing.html',
  '/Users/mao/.openclaw/workspace/AI_creator_publish/dist_html/AI_creator_qualification.html',
  '/Users/mao/.openclaw/workspace/AI_creator_publish/dist_html/AI_creator_settlement.html',
  // publish_two
  '/Users/mao/.openclaw/workspace/AI_creator_publish_two/AI_creator_B_creator.html',
  '/Users/mao/.openclaw/workspace/AI_creator_publish_two/index.html',
  // root
  '/Users/mao/.openclaw/workspace/AI_creator_qualification.html',
];

// 通用替换规则（简单直接的替换）
const globalReplacements = [
  // 主按钮背景色 #00b5e5 → #00A1D6
  { from: /background:\s*#00b5e5;\s*color:\s*white;/g, to: 'background: #00A1D6; color: white;' },
  // 主按钮 hover #00a1d6 → #00B5E5
  { from: /background:\s*#00a1d6;?/g, to: 'background: #00B5E5;' },
  // 主按钮 disabled #ccc → 规范色
  { from: /background:\s*#ccc;\s*cursor:\s*not-allowed;/g, to: 'background: #F4F4F4; border: 1px solid #E7E7E7; color: #C0C0C0; cursor: not-allowed;' },
  // 次按钮背景 white → #E7E7E7
  { from: /background:\s*white;\s*color:\s*#666;\s*border:\s*1px\s+solid\s+#d9d9d9;/g, to: 'background: #E7E7E7; color: #505050;' },
  { from: /background:\s*white;\s*color:\s*#666;\s*border:\s*1px\s+solid\s+#e0e0e0;/g, to: 'background: #E7E7E7; color: #505050;' },
  // 次按钮 hover
  { from: /border-color:\s*#00b5e5;\s*color:\s*#00b5e5;/g, to: 'background: #F4F4F4;' },
  { from: /border-color:\s*#00b5e5;\s*color:\s*#00b5e5;?/g, to: 'background: #F4F4F4;' },
];

// 对每个文件执行替换
files.forEach(file => {
  let content = fs.readFileSync(file, 'utf8');
  let modified = false;
  
  globalReplacements.forEach(rule => {
    if (content.match(rule.from)) {
      content = content.replace(rule.from, rule.to);
      modified = true;
    }
  });
  
  // 额外处理：resubmit-btn 等自定义按钮
  content = content.replace(
    /\.resubmit-btn\s*{\s*margin-top:\s*20px;\s*padding:\s*12px\s+40px;\s*background:\s*#00A1D6;\s*color:\s*white;\s*border:\s*none;\s*border-radius:\s*8px;\s*font-size:\s*15px;\s*font-weight:\s*500;\s*cursor:\s*pointer;\s*transition:\s*all\s+0\.3s;\s*}\s*\.resubmit-btn:hover\s*{\s*background:\s*#00B5E5;\s*}/g,
    '.resubmit-btn {\n            margin-top: 20px;\n            padding: 12px 40px;\n            background: #00A1D6;\n            color: white;\n            border: none;\n            border-radius: 8px;\n            font-size: 15px;\n            font-weight: 500;\n            cursor: pointer;\n            transition: all 0.3s;\n        }\n        .resubmit-btn:hover {\n            background: #00B5E5;\n        }'
  );
  
  if (modified) {
    fs.writeFileSync(file, content, 'utf8');
    console.log('✅', path.basename(file));
  } else {
    console.log('⏭️', path.basename(file), '- no changes');
  }
});

console.log('\nDone!');
