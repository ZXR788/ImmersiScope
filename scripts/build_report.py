from pathlib import Path
import json,re
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
R=Path(__file__).resolve().parents[1];E=json.loads((R/'web/experience.json').read_text());B=json.loads((R/'web/robustness_summary.json').read_text());S=json.loads((R/'web/analysis.json').read_text());doc=Document();sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11);sec.top_margin=sec.bottom_margin=Inches(.65);sec.left_margin=sec.right_margin=Inches(.75)
for nm in ['Normal','Title','Subtitle','Heading 1','Heading 2','Caption']:
 st=doc.styles[nm];st.font.name='Arial Unicode MS';st.font.color.rgb=RGBColor(0,0,0);st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Arial Unicode MS')
 for b in list(st.element.iter(qn('w:pBdr'))):b.getparent().remove(b)
normal=doc.styles['Normal'];normal.font.size=Pt(10.5);normal.paragraph_format.line_spacing=1.15;normal.paragraph_format.space_after=Pt(5)
doc.styles['Title'].font.size=Pt(20);doc.styles['Title'].paragraph_format.space_after=Pt(12)
for nm,size in [('Heading 1',16),('Heading 2',12)]:
 st=doc.styles[nm];st.font.size=Pt(size);st.paragraph_format.space_before=Pt(8);st.paragraph_format.space_after=Pt(5)
doc.styles['Caption'].font.size=Pt(9);doc.styles['Caption'].paragraph_format.space_after=Pt(8)
def p(t):return doc.add_paragraph(t)
chapter=1;subsection=0;figure_number=0
def clean(t):return re.sub(r'^\d+(?:\s+\d+)?\s+','',t)
def h(t):
 global subsection
 subsection+=1
 return doc.add_heading(f'{chapter}.{subsection} '+clean(t),2)
def page(t):
 global chapter,subsection
 chapter+=1;subsection=0
 pp=doc.add_heading(f'{chapter} '+clean(t),1);pp.paragraph_format.page_break_before=True

def table(headers,rows,widths=None):
 t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 if widths:
  for col,w in zip(t.columns,widths):col.width=Inches(w)
 for cell,text in zip(t.rows[0].cells,headers):cell.text=str(text)
 for row in rows:
  for cell,text in zip(t.add_row().cells,row):cell.text=str(text)
 for ri,row in enumerate(t.rows):
  trpr=row._tr.get_or_add_trPr();nosplit=OxmlElement('w:cantSplit');trpr.append(nosplit)
  if ri==0:trpr.append(OxmlElement('w:tblHeader'))
  for ci,c in enumerate(row.cells):
   if widths:c.width=Inches(widths[ci])
   c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   pr=c._tc.get_or_add_tcPr();bo=OxmlElement('w:tcBorders')
   for side in ['top','left','bottom','right']:
    el=OxmlElement('w:'+side);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'D9D9D9');bo.append(el)
   pr.append(bo);mar=OxmlElement('w:tcMar')
   for side in ['top','left','bottom','right']:
    el=OxmlElement('w:'+side);el.set(qn('w:w'),'60');el.set(qn('w:type'),'dxa');mar.append(el)
   pr.append(mar)
   if ri==0:
    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8EDF2');pr.append(shade)
   for pp in c.paragraphs:
    pp.paragraph_format.space_after=Pt(2);pp.paragraph_format.line_spacing=1.05
    for run in pp.runs:run.font.size=Pt(9.5)
 spacer=p('');spacer.paragraph_format.space_after=Pt(3);spacer.paragraph_format.line_spacing=Pt(1);spacer.add_run(' ').font.size=Pt(1)

def fig(name,caption,width=6.6):
 global figure_number
 figure_number+=1
 caption=f'图 {figure_number} '+re.sub(r'^图\s*\d+\s*','',caption)
 pp=doc.add_paragraph();pp.paragraph_format.space_after=Pt(3);pp.paragraph_format.keep_with_next=True;pp.alignment=WD_ALIGN_PARAGRAPH.CENTER
 run=pp.add_run();run.add_picture(str(R/'screenshots'/name),width=Inches(width));shape=run._r.xpath('.//wp:docPr')
 if shape:shape[0].set('descr',caption)
 pp=doc.add_paragraph(caption,style='Caption');pp.alignment=WD_ALIGN_PARAGRAPH.CENTER

RELATION = '''
page('沉浸式体验与开放词汇分割怎样结合')
p('本项目把分割掩码当作全景场景中的辅助信息，而不只把它作为算法输出。场景给出用户正在看的内容，文本查询指定需要关注的对象，模型给出对应区域，叠加样式决定这些区域怎样显示。评价对象是这一过程中的信息质量和呈现代价。')
h('从文本查询到场景辅助')
p('以水边全景为例，用户选择 water 查询，希望找到水面。CLIPSeg 以图像和文本为输入，输出每个像素与查询匹配的概率；阈值将概率变为二值区域，页面再把区域画成半透明高亮或轮廓。将查询改为 building 或 sky，可以在同一视窗中检查其他对象。这种文本指定目标的方式，与预先固定类别的普通分割界面不同。')
p('前端使用已经完成的查询集合。模型推理在 Python 中离线运行，网页负责切换相应结果；当前没有任意新文本输入，也没有在自由转动视角时实时调用模型。它验证了语义辅助的评价方法与展示流程，而不是一个完整的实时 AR 系统。')
table(['场景中的问题','分割相关检查','体验评价中的含义'],[['画面模糊后提示是否还正确','同图不同画质下的 IoU、召回和错误叠加','辅助信息是否仍可用'],['同一查询的区域是否漂移','退化与清晰预测的掩码一致性；另有 12 px 平移对照','提示能否在输入变化时保持稳定'],['提示过多会不会挡住场景','填充／轮廓的显示面积与 α 加权面积','信息提供与画面占用的取舍'],['换种说法或目标不存在时会怎样','提示模板、同义表达、缺席类别和阈值实验','减少误提示，同时留意漏提示']],[2.35,2.35,2.2])
h('三种证据分别回答什么')
p('全景视窗实验保持朝向不变，只改变画质，可以把呈现退化和语义区域变化放在一起看。但该场景没有像素真值，因此再用 VOC 标注检验区域是否正确。已有研究的 66 人评分则提供视觉质量的主观证据。三部分数据没有共同的逐刺激标签，报告分别分析，不计算跨数据集相关，也不把它们加权成一个“沉浸分数”。')
p('例如，截图中的 JPEG 10 视窗仍能辨认海面，但 water 区域与清晰预测的一致性只有约 68.9%。这说明只看场景图像还不够，需要进一步检查辅助信息。这个数值本身并不代表用户的沉浸感降低了 31.1%。')
'''
HOME = '''
page('界面一 评价概览与主要发现')
fig('01_评价概览.png','评价概览的研究问题和两个主要入口',5.0)
fig('02_主要发现.png','准确性退化 遮挡面积与评分偏移三项发现',5.0)
p('首页先给出“画面清晰，语义提示就可靠吗”这一具体问题，并用同一视窗的 water 掩码作例子。两个主要入口分别进入全景体验和语义辅助实验；下方三项发现从真实结果文件读取，分别解释画质退化、叠加面积和评分偏移。')
p('公开评分的详细图表默认折叠，点击“展开主观评分分析”或对应摘要后打开。这样可以先理解项目要评价什么，再决定是否深入查看统计证据。首页的曲线条和数字来自 JSON，预览区域使用真实 PNG 掩码通过 CSS 遮罩叠加，不是手绘高亮。')
'''
TRACE = '''
page('浏览日志与公开方向记录')
fig('05_公开轨迹.png','公开参与者方向记录的选择与角距离曲线',6.6)
h('本地浏览日志')
p('全景工作台在浏览器内存保存最近的交互采样，点击“导出浏览日志”生成 JSON。记录中包含 time_ms、yaw_rad、pitch_rad、fov、condition、automatic 和 p95_frame_ms；另有最近最多 3000 帧的帧间隔。事件采样上限为 7200 条，页面刷新后内存记录清空。')
table(['可观察内容','用途与解释'],[['朝向和 FoV','核查浏览者当前看到的方向与视野设置'],['画质和自动模式','区分清晰／低分辨率／模糊，以及手动／自动探索'],['近期帧间隔 P95','定位浏览器呈现卡顿，不等于运动到光子延迟'],['导出文件来源字段','标记为本地演示日志，避免与公开参与者数据混淆']],[2.0,4.9])
h('公开方向曲线')
p('下拉框包含公开参与者 1 的 115 段方向记录，共 9808 个有效采样。extract_trajectories.py 从 All 文件读取三维向量，将其单位化，计算与该段首个有效方向的夹角 arccos(vₜ·v₀)，再输出时间与角距离。每段独立处理，避免把切换刺激时的跳变算成连续动作。')
p('这些方向记录属于原研究的刺激，不对应上方 Venice 场景，所以平台只画曲线，没有把它们投射到演示全景，也没有把方向变化自动解释为投入、眩晕或舒适程度。')
'''
BENCHMARK_UI = '''
page('语义辅助实验室中的标注数据模式')
fig('07_标注语义对比.png','标注模式下的目标区域 退化图像与模型输出',5.7)
p('将“实验”切换为标注数据压力测试后，左图用真实目标掩码作参照，右图显示所选画质、提示和阈值下的预测。页面固定展示前 12 张测试样本，全部 80 张参与统计。它补上了全景演示没有像素真值的不足。')
table(['控件或指标','实际功能'],[['样本和呈现条件','选择预定图像，切换清晰、JPEG、模糊、降分辨率条件'],['提示和阈值','切换三种表达及 0.3／0.5／0.7 阈值对应的真实结果'],['填充／轮廓／隐藏与透明度','改变 Canvas 画法，不重新运行模型，也不改变已存指标'],['IoU 召回 错误区域 Brier','分别检查匹配、漏检、误叠加与概率误差']],[2.1,4.8])
'''
POLICY_UI = '''
page('呈现策略与结果导出')
fig('10_呈现策略.png','填充 轮廓与按需显示情景的汇总表',6.7)
p('这一模块把分割结果转成信息呈现问题：掩码已经算出来，显示多少、以什么方式显示，还会改变场景的可见范围。表格固定使用阈值 0.5 的模型结果，比较区域填充、轮廓以及 20%／50% 显示占空比情景。')
h('表格的四列分别表示什么')
table(['列','计算方式'],[['显示像素占比','显示区域在有效图像中的面积比例'],['α 加权遮挡','透明度乘显示面积，作为简单的遮挡技术代理'],['错误高亮占比','非目标却被高亮的有效像素比例'],['信息可用时长','常驻为 100%；按需情景按设定的占空比折算']],[1.7,5.2])
p('填充设置 α＝0.45，轮廓设置 α＝0.90。轮廓由掩码边缘再膨胀一像素得到。按需情景直接按 20% 或 50% 折算时间平均面积，没有收集用户请求频率，因此不能据此宣布按需显示更受欢迎。')
p('页面上方透明度滑杆只改变当前图像的显示效果，不会修改此表的固定实验设置。下方的压力测试 CSV、配对统计 JSON 和全景视窗 JSON 可直接下载；基础方法和主观评分页另外提供各自的数据下载。')
'''
BASELINE_UI = '''
page('基础方法对照模块')
fig('11_基础方法对照.png','基础方法页面中的标注对比与扰动预测',6.3)
p('从语义实验室顶部的“原始基线”进入本页。样本菜单包含全部 237 张有效图像，并标明 calibration 或 test；页面下方方法表只汇总 222 张测试图像。左侧是真实标注，右侧为所选方法预测。')
table(['操作','结果'],[['选择方法','单提示、提示集成、集成加平滑的真实输出互相切换'],['调整透明度','改变标注和预测的叠加强度'],['切换扰动后预测','显示平移输入的预测，已逆变换对齐到原图'],['全屏对比','扩大双图，退出后恢复普通布局'],['下载 CSV／JSON','获取逐图记录；下载包含 calibration 与 test，需按 split 区分']],[1.7,5.2])
p('顶部卡片展示 IoU、边界 F1、扰动一致性和前景比例；方法表另有 Dice 与推理耗时。耗时来自共享 RTX 5090，只计模型前向和输出上采样，不是整个交互过程的响应时间。')
'''

doc.add_paragraph('沉浸式全景体验与语义辅助评价平台的设计与实验',style='Title');p('ImmersiScope 项目报告\n沉浸式体验课程期末项目　2026 年 12 月')
doc.add_heading('1 项目概述',1)
h('项目要解决的问题')
p('在全景场景中，画面质量、浏览过程和辅助信息都会影响使用体验。例如，画面被压缩后，建筑轮廓仍然能看清，但语义高亮可能已经偏移；高亮区域显示得太多，又会遮住场景。只看一张分割效果图，或者只给出一个平均评分，都不容易判断问题出在哪里。')
p('本项目实现了一个本地运行的评价平台。平台一部分分析已有研究的真实主观评分，查看不同实验室是否给出了相近评价；另一部分用全景视窗和开放词汇分割结果，比较画质变化、查询表达和叠加方式带来的影响。用户可以在网页中切换条件、查看图像与指标，也可以进入 360° 场景自由浏览并导出浏览日志。')
h('1 1 已完成的功能')
table(['功能','用户可以做什么'],[['评价概览','查看实验入口、样本规模、实验室评分关系和场景差异'],['评分检视','按场景和刺激筛选，查看评分分布、MOS、区间和原表差异'],['全景浏览','拖动或用方向键改变视角，调整 FoV，切换画质和自动探索'],['语义辅助对比','选择视窗、查询、退化条件、阈值和叠加方式，比较图像与掩码'],['实验结果展示','查看画质退化曲线、提示词与阈值对照、误提示和遮挡统计'],['数据导出','下载实验 JSON／CSV，或导出当前浏览过程的本地日志']],[1.25,5.65])
h('1 2 项目交付形式')
p('项目包含 Python 实验脚本、HTML／CSS／JavaScript 前端、公开数据子集、模型推理结果和运行说明。常规演示读取已计算的结果，不需要 GPU；需要重新运行分割实验时，再安装模型依赖并指定数据路径。平台没有训练新的分割网络，也没有新招募参与者。')

exec(RELATION)
page('2 系统怎样运行')
h('2 1 离线计算与前端展示分开')
p('系统按“数据准备—实验计算—结果保存—页面展示”的顺序运行。Python 负责读取评分、生成退化图像、调用 CLIPSeg、计算指标和统计区间；结果写入 JSON、CSV 及 PNG 文件。浏览器通过 fetch 读取这些文件，再将筛选结果画成散点、柱状图、折线和语义叠加图。')
p('这种结构适合课堂演示：页面打开后即可比较真实结果，不受模型下载和显存影响。页面中的样本和查询来自已经完成的实验集合。选择提示词会切换对应结果，不会在浏览器中重新调用模型；当前版本也没有任意文本实时分割接口。')
table(['文件或目录','实现内容'],[['start.js / start.command','使用 Node 或 VS Code 启动本地 HTTP 服务，并打开浏览器'],['src/evaluate_experience.py','读取逐人评分，复算 MOS，计算实验室差异和 bootstrap 区间'],['src/experiment.py','完成基础分割、提示集成、平滑及平移一致性实验'],['src/robustness.py','生成 9 种条件，运行正查询和缺席查询，计算阈值及呈现策略指标'],['src/viewport_experiment.py','从全景图提取透视视窗，运行语义查询并计算 SSIM'],['src/analyze_robustness.py','按原始图像作配对统计，汇总各实验结果'],['web/','保存前端页面、实验 JSON／CSV、图像预览和二值掩码']],[2.4,4.5])
h('2 2 一次页面操作的数据流')
p('以语义辅助页为例：页面首先加载 robustness.json 与 viewports.json。用户选择“全景视窗—y0_p0—JPEG 10—water”后，脚本根据这些字段找到记录，更新 SSIM、语义一致性和区域占比，同时加载清晰参考图、退化图及相应掩码。切换为“轮廓线”时，只改变 Canvas 的绘制方式，不改变模型预测。')
p('图像异步加载期间如果又切换样本，旧请求可能晚于新请求返回。lab.js 用递增的 token 标记当前操作，只允许最新操作完成绘制，避免页面出现“指标是新样本、图像却是旧样本”的情况。')

page('3 数据来源与结果文件')
h('3 1 三类数据各自承担的任务')
table(['数据','实际使用内容','用途'],[['全景质量公开评分','100 个刺激 × 66 人，5 个场景，6600 个评分；另取参与者 1 的方向记录','分析主观质量评价和浏览轨迹示例'],['PASCAL VOC2012','基础实验有效 237 张，其中测试 222 张；扩展实验取测试集前 80 张','用像素标注检查语义区域是否正确'],['Venice Sunset 全景','一张 2048×1024 的 CC0 全景图，生成 18 个透视视窗','360° 演示及画质与语义稳定性实验']],[1.45,2.85,2.6])
p('公开评分来自 Šimka 等发布的数据包，包含 CTU 30 人与 BUT 36 人的逐项评分，取值为 1–5。方向记录与评分表不具有完全相同的条目集合，因此轨迹页单独展示公开参与者 1 的记录，不强行与每个 MOS 配对。')
p('VOC 图像与掩码统一到 256×256，图像使用常规缩放，标注使用最近邻缩放。255 表示忽略区域，计算指标时排除。每图选择一个面积不少于 128 像素的前景类别，评价任务是文本条件二元分割。全景场景来自 Poly Haven，作者 Greg Zaal；它与公开评分中的图像不同，所以页面没有给该演示场景附上 MOS。')
h('3 2 结果怎样保存')
table(['结果文件','主要字段或内容'],[['experience.json','刺激 ID、场景、逐人评分、复算 MOS、原表 MOS、区间和实验室均值'],['results.json 与 metrics.csv','基础分割各方法的逐图指标'],['robustness.json 与 robustness.csv','图像、条件、提示形式、阈值，以及 IoU、召回、误叠加、Brier 等'],['negatives.csv 与 policies.csv','缺席查询误叠加结果；叠加样式和占空比情景的面积统计'],['viewports.json','视窗方位、俯仰、画质条件、SSIM、查询掩码一致性'],['assets 等图像目录','图像预览、标注和模型二值掩码，供前端直接加载']],[2.5,4.4])
p('原始评分表和提取的方向记录保存在 data/，统计汇总另存 results/。主观数据包内声明为 CC BY-NC-SA 4.0，项目保留了版权说明；VOC 图像保留原始来源权利，课程包用于非商业研究演示。')

h('数据与模型来源')
refs=['Šimka 等 全景质量公开数据及关联论文 DOI 10.1109/ACCESS.2024.3478793 https://zenodo.org/records/10422786','Lüddecke 与 Ecker Image Segmentation Using Text and Image Prompts 2022 https://arxiv.org/abs/2112.10003','PASCAL VOC2012 https://www.robots.ox.ac.uk/~vgg/projects/pascal/VOC/voc2012/','Greg Zaal Venice Sunset Poly Haven CC0 https://polyhaven.com/a/venice_sunset']
for i,text in enumerate(refs,1):
 pp=p(str(i)+' '+text);pp.paragraph_format.space_after=Pt(2);pp.paragraph_format.line_spacing=1.0
 for run in pp.runs:run.font.size=Pt(8)

exec(HOME)

page('5 界面二 评分分析与逐项检视')
fig('03a_实验室评分.png','图 2 跨实验室评分关系与场景差异',5.8)
fig('03_评分检视.png','图 3 以 flowers12jpg 为例查看原始评分分布',5.8)
p('散点中的每个点代表一个刺激，点击后进入对应评分详情。评分检视可以先选场景，再选刺激；系统显示 66 人的五档评分人数、MOS、标准差和 95% 区间，并同时保留原表 MOS。例如 flowers12jpg 的复算 MOS 约为 3.348，标准差约为 1.157，说明同一均值背后仍存在较大的个体分歧。')

page('6 界面三 全景体验工作台')
fig('04_全景体验.png','图 4 360° 浏览与本地呈现条件切换',6.5)
p('用户可以拖动画面或按方向键调整朝向，通过滑杆改变 40–110 度的 FoV，使用“自动探索”让视角连续转动，也可以一键复位。清晰、低分辨率和模糊三种模式用于直接观察呈现差异。')
p('panorama.js 使用 WebGL。片元着色器先把屏幕坐标变成视线方向，再应用方位与俯仰旋转，将方向映射到全景纹理的经纬度坐标。低分辨率模式对纹理坐标量化，模糊模式进行邻域纹理采样。这些实时演示处理与离线实验的具体退化算子不同，不共用一组实验分数。')
p('页面每约 0.5 秒记录朝向、FoV、画质和自动模式，并更新近期帧间隔 P95。点击导出可得到本地 JSON。记录只保存在浏览器内存，页面隐藏时暂停帧间隔累积。全屏按钮可进入全屏，使用浏览器的退出方式恢复。下方还可以选择公开方向记录，查看相对初始方向的角距离曲线。')

exec(TRACE)
page('7 界面四 语义辅助体验实验室')
fig('06_全景语义对比.png','图 5 同一全景视窗在清晰与 JPEG 10 条件下的 water 查询结果',6.0)
p('左侧是清晰参考及其语义区域，右侧是当前条件下的实际预测。顶部可选择实验、样本、画质、查询和叠加方式，透明度滑杆只影响显示。截图中的视窗朝向为 0°／0°，右侧 SSIM 为 0.825，water 掩码与清晰预测的一致性为 68.9%。')
p('Canvas 先绘制图像，再将掩码的非零像素转成带透明度的绿色像素。轮廓模式提取掩码边缘并膨胀一像素。选择标注数据压力测试后，左侧改为真实标注，右侧可切换三种提示和 0.3／0.5／0.7 阈值。全景模式提供 18 个视窗与 water、building、sky 三个查询；阈值固定为 0.5。标注模式提供预定的前 12 张样本，统计使用全部 80 张。下方曲线与表格是整组固定汇总，不会随上方样本、透明度或显示样式改变。')

exec(BENCHMARK_UI)
page('8 界面五 实验汇总与策略比较')
fig('08_条件曲线.png','图 6 九种条件下的画质与语义指标',6.7)
fig('09_阈值与提示.png','图 7 阈值和提示表达的对照表',6.7)
p('条件曲线将全景 SSIM、全景语义一致性和标注集 IoU 放在同一条件轴上，便于发现哪种退化更容易引起问题。三条曲线不是同一组图像，页面没有计算它们之间的逐样本相关。横轴各退化条件也不是等距的严重度。')
p('对照表展示阈值提高后召回与误叠加怎样变化，以及文本表达的差异。继续向下可查看填充、轮廓和按需显示情景的遮挡统计，并下载 CSV／JSON。lab.js 从逐项结果汇总这些表格，报告中的图像配对区间则由 Python 脚本计算。')

exec(POLICY_UI)
exec(BASELINE_UI)
page('9 实验怎样开展 主观评分与全景视窗')
h('9 1 公开主观评分实验')
p('首先从评分表读取 100 个刺激和 66 个评分列，检查缺失值与量表范围，然后按刺激分别计算 CTU、BUT 和合并均值。用 Pearson 相关比较线性关系，用 Spearman 相关比较排序，再计算每个刺激的 BUT−CTU 差值。参考图像另作排除检查，避免结论只由 reference 条目拉高。')
p('不确定性分析在实验室内抽取参与者：CTU 每次有放回抽取 30 人，BUT 抽取 36 人，重复 10000 次，随机种子为 2026。抽中某个人时，保留其全部刺激评分，因此不会把同一人的 100 次评分当成独立样本。各刺激 MOS 和整体实验室差值都据此形成百分位区间。')
p('另做 1000 次分半实验：CTU 分为 15／15 人、BUT 分为 18／18 人，两半各 33 人，比较两组刺激均值并作 Spearman–Brown 修正。这个实验检查聚合评分对参与者划分是否稳定。')
h('9 2 全景视窗与画质退化实验')
p('从同一全景提取 18 个 256×256 透视视窗。方位取 −180、−120、−60、0、60、120 度，俯仰取 −25、0、25 度，FoV 固定为 80 度。viewport_experiment.py 对每个像素建立单位射线，旋转后映射回全景，并用双线性采样得到视窗，经度方向循环处理接缝。')
table(['条件组','实际处理'],[['清晰','保留原始视窗'],['JPEG','质量参数取 60、30、10'],['模糊','Pillow GaussianBlur 半径取 1、2、3'],['降分辨率','降为 128×128 或 64×64，再用双线性恢复']],[1.5,5.4])
p('每个视窗的 9 种条件都运行 CLIPSeg，查询固定为 water、building、sky，共得到 162 个视窗条件、486 个查询掩码。SSIM 对照清晰视窗；语义一致性对照同一查询的清晰预测。汇总固定使用清晰预测非空的 42 个视窗查询，避免把双空掩码算作满分。')
p('CLIPSeg 使用公开的 CIDAS/clipseg-rd64-refined 权重，模型输出 logits，经双线性上采样到 256×256 后取 sigmoid，再以 0.5 阈值得到掩码。这里使用已有模型，没有训练或微调。')

page('10 实验怎样开展 标注验证与呈现策略')
h('10 1 标注数据多因素实验')
p('基础实验按固定种子从 VOC validation 抽取 240 张图像，其中 237 张有符合条件的目标；前 16 个抽样位置的有效 15 张标记为 calibration，未用于调参，其余 222 张为测试集。扩展实验取这 222 张的前 80 张，目标类别保持不变。')
table(['因素','设置'],[['输入条件','与全景实验相同的 9 种条件'],['查询表达','类别名称；a photo of a 类别；预先固定的同义表达'],['输出阈值','0.3、0.5、0.7，由同一概率图计算'],['统计规模','80×9×3×3＝6480 行指标，原始图像只有 80 张']],[1.5,5.4])
p('每图每条件一次批处理包含三个目标查询和一个缺席查询。缺席类从该图 VOC 标注未出现的类别中，按图像索引轮换选择；比较其预测区域占有效像素的比例。三个阈值产生 80×9×3＝2160 行缺席查询结果。')
p('主要指标为目标 IoU、Dice、两像素容差边界 F1、召回率和错误叠加占比。IoU＝交集像素数／并集像素数；召回率＝正确检出的目标像素／全部目标像素；错误叠加占比＝非目标却被高亮的有效像素／全部有效像素。Brier 和十档 ECE 另作概率输出诊断。')
h('10 2 呈现策略比较')
p('在阈值 0.5 的真实掩码上，比较 α＝0.45 的区域填充与 α＝0.90 的轮廓。记录显示像素占比和 α×显示像素占比，后者作为遮挡量的简单代理。按需 20%／50% 则是假定只在相应比例时间内显示，面积和信息可用时间都按该占空比折算，不是参与者使用行为。')
h('10 3 基础方法与统计对照')
p('基础实验另外比较单提示、三个提示的概率平均、平均后 sigma＝1.5 平滑。将输入水平循环平移 12 像素，预测逆变换后排除最右 12 列，再计算一致性；它是二维可控扰动，不是实拍时间序列。')
p('扩展实验以图像为单位做 10000 次配对 bootstrap：同一次抽样中保持清晰与退化条件对应。这样得到的是 80 张图像上的条件差，而不是把数千行重复条件记录当成独立样本。')

page('11 实验结果 评分可靠性与呈现退化')
h('11 1 主观评分结果')
table(['比较量','结果'],[['Pearson／Spearman',f"{E['pearson']:.4f}／{E['spearman']:.4f}"],['去除 reference 后 Pearson',f"{E['pearson_without_references']:.4f}"],['BUT−CTU 的平均差',f"{E['mean_lab_difference']:.3f} 分"],['平均差的 95% 区间',f"[{E['mean_lab_difference_ci95'][0]:.3f}, {E['mean_lab_difference_ci95'][1]:.3f}]"],['修正分半相关中位数',f"{E['split_half_corrected_median']:.4f}"]],[3.65,3.25])
p('两个实验室的评分排序相近，但 BUT 的分数整体更高。相关系数衡量共同变化，并不能消除这种偏移。评分工作台因此同时展示相关、差值和个体分布，而不只放一个相关系数。')
p('数据复算还发现 52 项原表 MOS 与逐人评分直接平均的差异超过三位小数舍入容差，最大约 0.046 分。平台保存两种值，主分析使用可由原始评分复算的均值。现有文件没有说明差异原因，本项目没有自行改写原表。')
h('11 2 画质变化后的语义结果')
table(['条件','全景 SSIM','全景语义一致性','VOC 目标 IoU'],[[label,f"{B['viewports'][key]['ssim']:.3f}",f"{B['viewports'][key]['semantic_consistency']:.3f}",f"{B['conditions'][key]['iou']['mean']:.3f}"] for key,label in [('clean','清晰'),('jpeg60','JPEG 60'),('jpeg30','JPEG 30'),('jpeg10','JPEG 10'),('blur1','模糊 1'),('blur2','模糊 2'),('blur3','模糊 3'),('resize128','128 像素'),('resize64','64 像素')]],[1.5,1.6,1.9,1.9])
p('标注集清晰条件的 IoU 为 0.777，JPEG 10 降至 0.648，模糊 3 降至 0.599。二者相对清晰条件的配对差分别约为 −0.128 和 −0.178，95% 区间分别为 [−0.189, −0.068]、[−0.258, −0.101]。强退化不仅改变画面，也会损伤辅助区域的正确性。')
p('全景一致性参照模型的清晰预测，准确性需由 VOC 标注验证。')

page('12 实验结果 提示误差与显示取舍')
h('12 1 阈值和缺席目标')
table(['阈值','目标 IoU','召回率','错误叠加','缺席查询误叠加'],[[t,f"{q['iou']:.3f}",f"{q['recall']:.3f}",f"{q['false_overlay']*100:.2f}%",f"{q['absent_false_overlay']*100:.2f}%"] for t,q in B['thresholds'].items()],[.8,1.2,1.2,1.55,2.15])
p('提高阈值后，目标召回由 0.860 降至 0.686，错误叠加由 4.13% 降至 0.73%。这说明降低干扰与保留辅助信息是两项需要同时检查的要求。缺席查询的结果也随阈值提高而下降，但这里的缺席只针对 VOC 已标注的 20 类，不能代表所有开放世界负例。')
h('12 2 查询表达与基础方法')
table(['提示表达','目标 IoU','召回率','Brier'],[[label,f"{B['prompts'][key]['iou']:.3f}",f"{B['prompts'][key]['recall']:.3f}",f"{B['prompts'][key]['brier']:.4f}"] for key,label in [('canonical','类别名称'),('template','描述模板'),('synonym','同义表达')]],[2.3,1.5,1.5,1.6])
p('描述模板在这 80 张图像和九条件的平均结果上较好；同义表达较弱。部分同义词实际改变了查询范围，例如 chair 与 seat，因此这个结果不能完全归因于“同义词理解”。在基础 222 张测试图像上，单提示、提示集成、集成加平滑的 IoU 分别为 0.741、0.724、0.721，说明提示集成和额外平滑并不一定带来提升。')
h('12 3 遮挡与信息可用性')
table(['策略','显示像素','α 加权遮挡','信息可用时间'],[[label,f"{B['policies'][key]['visible_pixel_fraction']*100:.2f}%",f"{B['policies'][key]['alpha_weighted_occlusion']*100:.2f}%",f"{B['policies'][key]['availability']*100:.0f}%"] for key,label in [('fill','区域填充'),('outline','轮廓'),('focus20','按需 20% 情景'),('focus50','按需 50% 情景')]],[2.3,1.5,1.6,1.5])
p('轮廓的显示面积明显小于区域填充，但用户是否更容易看懂轮廓，本项目没有测量。按需显示虽然降低时间平均遮挡，也同样缩短信息可用时间。因此页面将这些结果并列展示，保留用户按任务选择呈现方式的空间。')

page('13 运行方法与完成情况')
h('13 1 本地启动和复现')
p('Mac 可双击 start.command，或在 VS Code 终端运行 bash ./start.command。它调用现有 Node 或 VS Code 自带的运行环境，不需另装 Python；浏览器自动打开，端口占用时自动避让。保持终端开启，按 Control+C 停止。有 Node 时可直接 node start.js，Python 启动器也保留作备用。')
table(['要重新执行的内容','命令'],[['评分分析','python src/evaluate_experience.py --root .'],['公开轨迹处理','python src/extract_trajectories.py --root .'],['扩展分割实验','python src/robustness.py --data VOC路径 --base web/results.json --out web --n 80'],['全景视窗实验','python src/viewport_experiment.py --panorama web/panorama.jpg --out web'],['配对统计与结果检查','python src/analyze_robustness.py --root .\npython src/validate_results.py --root .']],[1.6,5.3])
p('CPU 分析依赖 NumPy 与 openpyxl。模型实验另外使用 PyTorch、Transformers、Pillow 和 SciPy，依赖文件均已提供。实际推理在 RTX 5090 上完成，环境为 PyTorch 2.7.1+cu128、Transformers 4.37.2；模型版本记录在 results/model_provenance.json。模型权重没有放进代码包。')
h('13 2 已完成的检查')
p('数据检查覆盖记录数量、配对键唯一性、阈值提高后的召回与假阳性单调关系、按需策略的面积折算，以及图像资源完整性。Chrome 功能检查覆盖首页筛选、全景旋转与自动探索、日志导出、实验条件／提示／阈值／轮廓切换；390 像素宽的移动布局未出现横向溢出。交付测试阻止外网请求，全部页面仍可演示；报告中的界面图均从交付目录实际截取。Windows 脚本随包提供，本次未作 Windows 实机验证。')
h('13 3 本项目的范围')
p('项目完成了主观评分分析、可交互的全景演示和语义辅助实验三部分。新增实验说明了哪些呈现条件容易引起辅助信息退化，界面则提供了逐项核查入口。当前仍使用单个演示全景，18 个视窗不是 18 个独立场景；语义页面是预计算结果对比，尚未接入自由浏览时的实时推理。')
p('视觉质量和技术指标也不能覆盖全部沉浸体验。本项目没有新增临场感、眩晕或认知负荷量表数据，因此结论限于已有主观质量评分和已完成的技术实验。后续若获得相同场景的主观评分与行为记录，可以进一步检验语义误差、遮挡和实际体验之间的关系。')
doc.core_properties.title='沉浸式全景体验与语义辅助评价平台的设计与实验';doc.core_properties.subject='ImmersiScope 项目功能 实现方法 界面与实验';doc.core_properties.author=''
doc.save(R/'docs/实验报告.docx');print('Saved report; images:',len(doc.inline_shapes))
