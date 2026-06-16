import matplotlib.pyplot as plt
import matplotlib
import numpy as np

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

# 横坐标：有效观看时长（万分钟）
x = np.linspace(0, 100, 500)  # 0到100万分钟

# ------------------
# 各家收益曲线（概念性模型，基于公开规则推导）
# 假设平台基础单价为1单位/万分钟，通过各家系数换算
# ------------------

# 红果 - 全版权仿真人（系数60×2=120）
# 有S+保底截距（约50万=5000元/分钟×100分钟）
redguo_coeff = 120
redguo_base = 50  # 保底截距（万元）
y_redguo = redguo_coeff * x + redguo_base

# 红果 - 非全版权2D（系数40×1=40）
redguo_2d_coeff = 40
y_redguo_2d = redguo_2d_coeff * x + 20  # A级保底约20万

# 火龙×腾讯 - 独家双平台叠加
# 火龙独家系数2 + 腾讯独家系数2，叠加
# 加上S+保底截距（约100万=10000元/分钟×100分钟）
huolong_coeff = 80  # 双平台叠加效应
huolong_base = 100  # 保底截距
y_huolong = huolong_coeff * x + huolong_base

# 爱奇艺 - 独家70%分成（2026年新规则）
# 与平台净收入挂钩，斜率中等，无保底截距
iqiyi_coeff = 35
y_iqiyi = iqiyi_coeff * x

# 腾讯动漫 - 基础稿费模式
# 接近固定收入，随观看时长增长缓慢（主要靠分成部分）
tencent_coeff = 8
tencent_base = 15  # 基础月稿费
y_tencent = tencent_coeff * x + tencent_base

# ------------------
# 绘图
# ------------------
fig, ax = plt.subplots(figsize=(12, 7))

ax.plot(x, y_redguo, 'r-', linewidth=2.5, label='红果漫剧（全版权仿真人，系数120）')
ax.plot(x, y_redguo_2d, 'r--', linewidth=1.5, alpha=0.7, label='红果漫剧（非全版权2D，系数40）')
ax.plot(x, y_huolong, 'b-', linewidth=2.5, label='火龙×腾讯（独家双平台叠加）')
ax.plot(x, y_iqiyi, 'g-', linewidth=2.5, label='爱奇艺（独家70%收入分账）')
ax.plot(x, y_tencent, 'orange', linewidth=2.5, label='腾讯动漫（基础稿费+低分成）')

# 标注截距点
ax.scatter([0], [redguo_base], color='red', s=80, zorder=5)
ax.annotate(f'红果S+保底\n{redguo_base}万', xy=(0, redguo_base), xytext=(5, 120),
            fontsize=9, arrowprops=dict(arrowstyle='->', color='red'))

ax.scatter([0], [huolong_base], color='blue', s=80, zorder=5)
ax.annotate(f'火龙S+保底\n{huolong_base}万', xy=(0, huolong_base), xytext=(5, 200),
            fontsize=9, arrowprops=dict(arrowstyle='->', color='blue'))

# 标注关键数据点（x=50万分钟处）
x_mark = 50
ax.axvline(x=x_mark, color='gray', linestyle=':', alpha=0.5)
ax.text(x_mark+2, 300, f'50万分钟处收益对比', fontsize=10, color='gray')

# 设置坐标轴
ax.set_xlabel('有效观看时长（万分钟）', fontsize=13)
ax.set_ylabel('作者收益（万元）', fontsize=13)
ax.set_title('短剧/漫剧平台 万播收益对比（基于当前结算规则）', fontsize=15, fontweight='bold')

ax.legend(loc='upper left', fontsize=10)
ax.grid(True, alpha=0.3)

# 添加注释
note_text = (
    '说明：\n'
    '• 斜率 = 类型系数 × 版权系数 × 平台基础单价\n'
    '• 截距 = 保底金额（有保底政策的平台）\n'
    '• 红果系数最高（全版权仿真人=120），但单价由平台动态确定\n'
    '• 爱奇艺2026年起不再设固定单价，改为收入分账\n'
    '• 腾讯动漫以固定稿费为主，分成增长较缓'
)
ax.text(0.55, 0.25, note_text, transform=ax.transAxes, fontsize=9,
        verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()
plt.savefig('/Users/mao/.openclaw/workspace/platform_comparison_chart.png', dpi=150, bbox_inches='tight')
plt.show()
print('图表已保存到 /Users/mao/.openclaw/workspace/platform_comparison_chart.png')
