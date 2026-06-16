const fs = require('fs');
const path = require('path');

const dir = '/Users/mao/.openclaw/workspace/output/UP动画三期';
const files = [
  'AI_creator_C_apply_empty.html',
  'AI_creator_C_apply.html'
];

for (const file of files) {
  const inputPath = path.join(dir, file);
  const outputPath = path.join(dir, file.replace('.html', '_embed.html'));
  
  let html = fs.readFileSync(inputPath, 'utf-8');
  
  // 1. Remove <header>...</header>
  html = html.replace(/<header[\s\S]*?<\/header>/gi, '');
  
  // 2. Remove <aside class="sidebar">...</aside>  
  html = html.replace(/<aside\s+class="sidebar"[\s\S]*?<\/aside>/gi, '');
  
  // 3. Unwrap <div class="layout-container"> → keep only <main class="main-content"> inner
  // Replace opening <div class="layout-container"> with nothing
  html = html.replace(/<div\s+class="layout-container"[^>]*>\s*/gi, '');
  // Replace closing </div> that matches (before </body> or end)
  // Find the </div> just before </main> or </body>
  html = html.replace(/\s*<\/div>\s*(\s*<\/main>\s*<\/body>)/i, '$1');
  // Also handle case where </div> is before </main>
  html = html.replace(/<\/main>\s*<\/div>/i, '</main>');
  
  // 4. CSS cleanup: remove header/sidebar/layout-container related rules
  const cssRulesToRemove = [
    /\.header\s*{[^{}]*}/g,
    /\.logo\s*{[^{}]*}/g,
    /\.user-info\s*{[^{}]*}/g,
    /\.nav-links\s*{[^{}]*}/g,
    /\.nav-link\s*{[^{}]*}/g,
    /\.nav-link:hover\s*{[^{}]*}/g,
    /\.user-profile\s*{[^{}]*}/g,
    /\.avatar\s*{[^{}]*}/g,
    /\.layout-container\s*{[^{}]*}/g,
    /\.sidebar\s*{[^{}]*}/g,
    /\.publish-btn-wrapper\s*{[^{}]*}/g,
    /\.publish-btn\s*{[^{}]*}/g,
    /\.menu\s*{[^{}]*}/g,
    /\.menu-item\s*{[^{}]*}/g,
    /\.menu-item\.active\s*{[^{}]*}/g,
    /\.header-nav\s*{[^{}]*}/g,
    /\.header-nav-item\s*{[^{}]*}/g,
    /\.header-nav-item:hover\s*{[^{}]*}/g,
    /\.header-icon\s*{[^{}]*}/g,
    /\.header-icon:hover\s*{[^{}]*}/g,
  ];
  
  for (const rule of cssRulesToRemove) {
    html = html.replace(rule, '');
  }
  
  // 5. Adjust .main-content: remove margin-left: 200px, padding-top references
  html = html.replace(/\.main-content\s*{([^}]*)}/, (match, content) => {
    let updated = content
      .replace(/margin-left:\s*200px;?\s*/g, '')
      .replace(/padding-top:\s*64px;?\s*/g, '');
    return `.main-content {${updated}}`;
  });
  
  // 6. Mobile: remove header/sidebar/layout related media query rules
  // Remove .header, .sidebar, .layout-container rules inside @media
  html = html.replace(/@media\s*\(max-width:\s*768px\)\s*{([\s\S]*?)}/g, (match, content) => {
    let cleaned = content
      .replace(/\.header\s*{[^{}]*}/g, '')
      .replace(/\.logo\s*{[^{}]*}/g, '')
      .replace(/\.nav-links\s*{[^{}]*}/g, '')
      .replace(/\.nav-link\s*{[^{}]*}/g, '')
      .replace(/\.user-info\s*{[^{}]*}/g, '')
      .replace(/\.user-profile\s+span\s*{[^{}]*}/g, '')
      .replace(/\.avatar\s*{[^{}]*}/g, '')
      .replace(/\.layout-container\s*{[^{}]*}/g, '')
      .replace(/\.sidebar\s*{[^{}]*}/g, '')
      .replace(/\.main-content\s*{([^}]*)}/g, (m, c) => {
        let u = c.replace(/margin-left:\s*0;?\s*/g, '').replace(/padding:\s*12px;?\s*/g, '');
        return `.main-content {${u}}`;
      });
    return `@media (max-width: 768px) {${cleaned}}`;
  });
  
  fs.writeFileSync(outputPath, html, 'utf-8');
  console.log(`Created: ${outputPath}`);
}
