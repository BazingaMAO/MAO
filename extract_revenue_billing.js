const fs = require('fs');

const inputPath = '/Users/mao/.openclaw/workspace/output/UP动画三期/AI_creator_C_apply_embed.html';
const outputPath = '/Users/mao/.openclaw/workspace/output/UP动画三期/AI_creator_revenue_billing_embed.html';

const html = fs.readFileSync(inputPath, 'utf-8');

// Extract content between <style> tags
const styleMatch = html.match(/<style>([\s\S]*?)<\/style>/i);
let styles = styleMatch ? styleMatch[1] : '';

// Remove header, sidebar, layout-container, banner, recommend-section, process-flow related styles
const cssRulesToRemove = [
  /\.header\s*{[^}]*}/g,
  /\.logo\s*{[^}]*}/g,
  /\.logo img\s*{[^}]*}/g,
  /\.header-nav\s*{[^}]*}/g,
  /\.header-nav-item\s*{[^}]*}/g,
  /\.header-icon\s*{[^}]*}/g,
  /\.user-info\s*{[^}]*}/g,
  /\.user-profile\s*{[^}]*}/g,
  /\.avatar\s*{[^}]*}/g,
  /\.avatar img\s*{[^}]*}/g,
  /\.username\s*{[^}]*}/g,
  /\.layout-container\s*{[^}]*}/g,
  /\.sidebar\s*{[^}]*}/g,
  /\.publish-btn\s*{[^}]*}/g,
  /\.publish-btn:hover\s*{[^}]*}/g,
  /\.menu\s*{[^}]*}/g,
  /\.menu-item\s*{[^}]*}/g,
  /\.menu-item:hover\s*{[^}]*}/g,
  /\.menu-icon\s*{[^}]*}/g,
  /\.process-banner\s*{[^}]*}/g,
  /\.process-banner-title\s*{[^}]*}/g,
  /\.process-flow\s*{[^}]*}/g,
  /\.process-step\s*{[^}]*}/g,
  /\.step-circle\s*{[^}]*}/g,
  /\.step-title\s*{[^}]*}/g,
  /\.step-desc\s*{[^}]*}/g,
  /\.series-card\s*{[^}]*}/g,
  /\.series-main\s*{[^}]*}/g,
  /\.series-cover\s*{[^}]*}/g,
  /\.series-body\s*{[^}]*}/g,
  /\.series-header\s*{[^}]*}/g,
  /\.series-title\s*{[^}]*}/g,
  /\.series-update\s*{[^}]*}/g,
  /\.series-stats-row\s*{[^}]*}/g,
  /\.series-stat\s*{[^}]*}/g,
  /\.series-stat strong\s*{[^}]*}/g,
  /\.series-actions\s*{[^}]*}/g,
  /\.series-btn\s*{[^}]*}/g,
  /\.series-btn:hover\s*{[^}]*}/g,
  /\.series-tag\s*{[^}]*}/g,
  /\.series-tag\.draft\s*{[^}]*}/g,
  /\.series-tag\.reviewing\s*{[^}]*}/g,
  /\.series-tag\.published\s*{[^}]*}/g,
  /\.series-timeline\s*{[^}]*}/g,
  /\.tl-step\s*{[^}]*}/g,
  /\.tl-step\.done\s*{[^}]*}/g,
  /\.tl-step\.current\s*{[^}]*}/g,
  /\.tl-dot\s*{[^}]*}/g,
  /\.tl-step span\s*{[^}]*}/g,
  /\.tl-step\.done span\s*{[^}]*}/g,
  /\.tl-step\.current span\s*{[^}]*}/g,
  /\.video-grid\s*{[^}]*}/g,
  /\.video-card\s*{[^}]*}/g,
  /\.video-thumb\s*{[^}]*}/g,
  /\.video-info\s*{[^}]*}/g,
  /\.video-title\s*{[^}]*}/g,
  /\.video-meta\s*{[^}]*}/g,
  /\.video-stats\s*{[^}]*}/g,
  /\.empty-state\s*{[^}]*}/g,
  /\.empty-icon\s*{[^}]*}/g,
  /\.empty-title\s*{[^}]*}/g,
  /\.empty-desc\s*{[^}]*}/g,
  /\.empty-btn\s*{[^}]*}/g,
  /\.empty-btn:hover\s*{[^}]*}/g,
  /\.pagination\s*{[^}]*}/g,
  /\.page-btn\s*{[^}]*}/g,
  /\.page-btn:hover\s*{[^}]*}/g,
  /\.page-btn\.active\s*{[^}]*}/g,
  /\.recommend-section\s*{[^}]*}/g,
  /\.recommend-header\s*{[^}]*}/g,
  /\.recommend-tabs\s*{[^}]*}/g,
  /\.recommend-tab\s*{[^}]*}/g,
  /\.recommend-tab:hover\s*{[^}]*}/g,
  /\.recommend-tab\.active\s*{[^}]*}/g,
  /\.recommend-panel\s*{[^}]*}/g,
  /\.recommend-panel\.active\s*{[^}]*}/g,
  /\.recommend-grid\s*{[^}]*}/g,
  /\.recommend-card\s*{[^}]*}/g,
  /\.recommend-cover\s*{[^}]*}/g,
  /\.recommend-cover img\s*{[^}]*}/g,
  /\.recommend-title\s*{[^}]*}/g,
  /\.recommend-up\s*{[^}]*}/g,
  /\.tab-bar\s*{[^}]*}/g,
  /\.tab-bar-inner\s*{[^}]*}/g,
  /\.filter-row\s*{[^}]*}/g,
  /\.filter-tabs\s*{[^}]*}/g,
  /\.filter-actions\s*{[^}]*}/g,
  /\.filter-action-link\s*{[^}]*}/g,
  /\.filter-action-link:hover\s*{[^}]*}/g,
  /\.content-area\s*{[^}]*}/g,
  /\.content-panel\s*{[^}]*}/g,
  /\.content-panel\.active\s*{[^}]*}/g,
];

for (const rule of cssRulesToRemove) {
  styles = styles.replace(rule, '');
}

// Build new HTML with just revenue and billing panels
const newHtml = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>UP动画开放平台 - 收益看板与账单明细</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", sans-serif;
            background: #f5f6fa;
            min-height: 100vh;
        }
        .main-content {
            flex: 1;
            padding: 24px;
            background: #f5f6fa;
        }
        ${styles}
    </style>
</head>
<body>
    <main class="main-content">
        <!-- 收益看板 -->
        <div class="card content-panel active" id="panel-revenue">
            <div class="revenue-stats-section">
                <div class="revenue-stats-grid">
                    <div class="revenue-stat-card">
                        <div class="revenue-stat-label">本月预估收益</div>
                        <div class="revenue-stat-value">¥2,580</div>
                    </div>
                    <div class="revenue-stat-card">
                        <div class="revenue-stat-label">激励剧集数</div>
                        <div class="revenue-stat-value">12</div>
                    </div>
                    <div class="revenue-stat-card">
                        <div class="revenue-stat-label">累计更新集数</div>
                        <div class="revenue-stat-value">36</div>
                    </div>
                    <div class="revenue-stat-card">
                        <div class="revenue-stat-label">累计激励收益</div>
                        <div class="revenue-stat-value">¥18,560</div>
                    </div>
                    <div class="revenue-stat-card">
                        <div class="revenue-stat-label-row">
                            <span>累计激励积分</span>
                            <span class="revenue-help-icon" style="cursor:pointer;color:#9499a0;font-size:12px;" onclick="showPointsModal()">?</span>
                        </div>
                        <div class="revenue-stat-value">2,580</div>
                        <div class="revenue-stat-compare"><a href="https://updream.bilibili.com/" target="_blank" class="revenue-stat-link">AI创作助手updream</a></div>
                    </div>
                </div>
            </div>

            <div class="revenue-card-header">
                <h2 class="revenue-card-title">我的合集收益</h2>
            </div>

            <div class="revenue-table-container">
                <table class="revenue-table">
                    <thead>
                        <tr>
                            <th>合集信息</th>
                            <th>累计激励收益</th>
                            <th>累计激励积分</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>
                                <div class="revenue-video-cell">
                                    <div class="revenue-video-thumb">🎬</div>
                                    <div class="revenue-video-info">
                                        <div class="revenue-video-title" onclick="window.open('https://www.bilibili.com/video/BV1xx411c7mD', '_blank')">AI动画：未来都市的黎明</div>
                                        <div class="revenue-video-date">2026-03-15 14:30</div>
                                    </div>
                                </div>
                            </td>
                            <td class="revenue-amount">¥1,285.80</td>
                            <td>258</td>
                            <td><button class="revenue-btn" onclick="showVideoData('AI动画：未来都市的黎明')">查看稿件数据</button></td>
                        </tr>
                        <tr>
                            <td>
                                <div class="revenue-video-cell">
                                    <div class="revenue-video-thumb">🎨</div>
                                    <div class="revenue-video-info">
                                        <div class="revenue-video-title" onclick="window.open('https://www.bilibili.com/video/BV2yy411c7mD', '_blank')">治愈系AI动画：小猫的奇幻冒险</div>
                                        <div class="revenue-video-date">2026-03-10 10:15</div>
                                    </div>
                                </div>
                            </td>
                            <td class="revenue-amount">¥892.30</td>
                            <td>178</td>
                            <td><button class="revenue-btn" onclick="showVideoData('治愈系AI动画：小猫的奇幻冒险')">查看稿件数据</button></td>
                        </tr>
                        <tr>
                            <td>
                                <div class="revenue-video-cell">
                                    <div class="revenue-video-thumb">🍂</div>
                                    <div class="revenue-video-info">
                                        <div class="revenue-video-title" onclick="window.open('https://www.bilibili.com/video/BV4aa411c7mD', '_blank')">秋意浓：AI生成的唯美风景短片</div>
                                        <div class="revenue-video-date">2026-02-20 09:00</div>
                                    </div>
                                </div>
                            </td>
                            <td class="revenue-amount">¥1,284.00</td>
                            <td>256</td>
                            <td><button class="revenue-btn" onclick="showVideoData('秋意浓：AI生成的唯美风景短片')">查看稿件数据</button></td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <div class="revenue-pagination">
                <button class="revenue-page-btn">&lt;</button>
                <button class="revenue-page-btn active">1</button>
                <button class="revenue-page-btn">2</button>
                <button class="revenue-page-btn">3</button>
                <button class="revenue-page-btn">...</button>
                <button class="revenue-page-btn">&gt;</button>
            </div>
        </div>

        <!-- 账单明细 -->
        <div class="card content-panel" id="panel-billing">
            <div class="billing-header">
                <h2 class="billing-title">我的账单</h2>
            </div>

            <div class="billing-table-container">
                <table class="billing-table">
                    <thead>
                        <tr>
                            <th>账期</th>
                            <th>合集名称</th>
                            <th>出账日</th>
                            <th>激励金额（元）</th>
                            <th>激励积分</th>
                            <th>账单状态</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>2026-02/</td>
                            <td>AI动画合集-科幻系列（5集）<br><span style="color: #999; font-size: 12px;">合集ID: 123456789</span></td>
                            <td>2026-03-20</td>
                            <td class="billing-amount">56.80</td>
                            <td>-</td>
                            <td class="billing-status-paid">已打款</td>
                        </tr>
                        <tr>
                            <td>2026-02/</td>
                            <td>治愈系AI动画-小猫系列（6集）<br><span style="color: #999; font-size: 12px;">合集ID: 987654321</span></td>
                            <td>2026-03-20</td>
                            <td class="billing-amount">78.50</td>
                            <td>200000</td>
                            <td class="billing-status-paid">已打款</td>
                        </tr>
                        <tr>
                            <td>2026-01/</td>
                            <td>AI动画合集-科幻系列（4集）<br><span style="color: #999; font-size: 12px;">合集ID: 123456789</span></td>
                            <td>2026-02-20</td>
                            <td class="billing-amount">45.20</td>
                            <td>-</td>
                            <td class="billing-status-paid">已打款</td>
                        </tr>
                        <tr>
                            <td>2026-01/</td>
                            <td>古风AI动画-武侠系列（4集）<br><span style="color: #999; font-size: 12px;">合集ID: 456789123</span></td>
                            <td>2026-02-20</td>
                            <td class="billing-amount">128.60</td>
                            <td>500000</td>
                            <td class="billing-status-paid">已打款</td>
                        </tr>
                        <tr>
                            <td>2026-01/</td>
                            <td>美食动画-料理之道（7集）<br><span style="color: #999; font-size: 12px;">合集ID: 369258147</span></td>
                            <td>2026-02-20</td>
                            <td class="billing-amount">89.30</td>
                            <td>-</td>
                            <td class="billing-status-paid">已打款</td>
                        </tr>
                        <tr>
                            <td>2025-12/</td>
                            <td>AI动画合集-古风系列（8集）<br><span style="color: #999; font-size: 12px;">合集ID: 456789123</span></td>
                            <td>2026-01-20</td>
                            <td class="billing-amount">67.40</td>
                            <td>200000</td>
                            <td class="billing-status-paid">已打款</td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <div class="billing-pagination">
                <button class="billing-page-btn">&lt;</button>
                <button class="billing-page-btn active">1</button>
                <button class="billing-page-btn">2</button>
                <button class="billing-page-btn">3</button>
                <button class="billing-page-btn">...</button>
                <button class="billing-page-btn">&gt;</button>
            </div>
        </div>
    </main>

    <script>
        function showVideoData(collectionName) {
            alert('查看稿件数据: ' + collectionName);
        }
        function showPointsModal() {
            alert('累计激励积分说明');
        }
    </script>
</body>
</html>`;

fs.writeFileSync(outputPath, newHtml, 'utf-8');
console.log('Created: ' + outputPath);
