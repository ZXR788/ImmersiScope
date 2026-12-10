# ImmersiScope 沉浸式全景体验与语义辅助评价平台

本项目是沉浸式体验课程期末项目。平台围绕三个问题组织：画面是否保留足够细节、语义提示是否准确稳定、叠加信息是否占用过多视野。开放词汇分割负责按文本查询生成场景区域，体验评价检查这些区域在画质变化和不同呈现策略下的表现。

这是本次交付的统一版本。首页、全部实验页面、截图和报告已同步，`docs/实验报告.docx` 为本包唯一正式报告。

## 1 立即打开前端

### macOS 只有 VS Code 也可运行

1. 完整解压，打开 `ImmersiScope` 文件夹。
2. 双击 `start.command`。脚本优先使用现有 Node.js；没有 Node 时，使用应用程序目录中 VS Code 自带的运行环境。
3. 浏览器自动打开，终端会打印实际地址，通常为 `http://127.0.0.1:8080/`。端口占用时自动改用下一个端口。
4. 保持该终端窗口开启。结束展示时按 `Control+C`。

若双击没有执行，在 VS Code 中打开这个项目，选择“终端 → 新建终端”，执行：

```sh
bash ./start.command
```

此方式不需要另装 Python，不运行 `pip` 或 `npm install`，也不需要 GPU。VS Code 应放在 `/Applications` 或 `~/Applications`。已在交付时使用本机 VS Code 自带 Node 运行并验证。

### 已有 Node.js

```sh
node start.js
```

指定端口、不自动开浏览器：`node start.js --port 8086 --no-browser`。

### Windows

双击 `start.bat`，使用现有 Node.js 或默认路径安装的 VS Code；也可在有 Node.js 的终端执行 `node start.js`。Windows 启动脚本已提供，本次交付验证在 macOS 上完成，未声明 Windows 实机测试。

### 已有 Python 的备用方式

```sh
python3 start.py
```

Windows 可用 `python start.py`。`start.py` 端口占用时使用 `--port 8081` 手动指定。不要直接双击 `web/index.html`，浏览器会限制本地 JSON 读取。

## 2 页面与功能

| 页面 | 入口 | 功能 |
| --- | --- | --- |
| 评价概览 | 首页 | 同视窗语义示例、三个评价问题、三项真实实验发现、两个主要模块入口 |
| 主观评分详情 | 首页“展开主观评分分析” | 100 个刺激的实验室散点、5 场景差异、场景/刺激筛选、评分人数分布、MOS/标准差/区间、复算说明、数据下载 |
| 全景体验工作台 | `panorama.html` | 拖动/方向键探索、滚轮及滑杆调整 FoV、三种实时画质、自动探索、复位、全屏、帧间隔和浏览日志、日志导出、115 段公开方向记录 |
| 语义辅助实验室 | `lab.html` | 全景/标注数据切换、视窗与样本、9 画质条件、查询/提示词、阈值、填充/轮廓/隐藏、透明度、指标、九条件曲线、阈值/提示/误提示对照、呈现策略表、数据下载 |
| 基础方法对照 | 实验室顶部“原始基线”，`semantic.html` | 237 张有效图像、三种方法、真实标注对比、平移后预测、透明度、全屏、222 张测试图像的汇总与 CSV/JSON 下载 |

**运行方式说明：** 360° 工作台实时渲染和记录浏览过程；语义实验页加载已完成的真实模型结果。下拉框切换的是预计算的条件，当前没有任意文本在线推理，也没有自由转动视角时的实时分割。网页不上传浏览日志。

## 3 沉浸式体验与开放词汇分割怎样结合

以 `water` 查询为例：全景视窗提供沉浸式场景中的可见内容，CLIPSeg 根据文本生成水面掩码，再以半透明区域或轮廓叠加。输入模糊或压缩后，区域可能缩小、漏掉目标或高亮错误位置；即使区域正确，过大的填充也会占用画面。

本项目因此分别评价画面保真度、语义正确性/稳定性与叠加面积，而不是只比较分割 IoU。18 个全景视窗把场景呈现与语义辅助放在一起；VOC 像素标注验证正确性；公开参与者评分补充视觉质量的真实主观证据。三类数据独立，不拼接成未经验证的“综合沉浸分”。

## 4 已完成的实验与数据规模

| 实验 | 设置 | 结果文件 |
| --- | --- | --- |
| 公开主观评分 | 100 刺激 × 66 人＝6600 评分；CTU 30 人、BUT 36 人；10000 次分层参与者 bootstrap、1000 次随机分半 | `web/experience.json`、`results/experience_summary.json` |
| 基础方法 | 固定种子抽取 240 图，237 有效；15 calibration 未调参，222 test；单提示/提示集成/集成后平滑，12 px 平移 | `web/results.json`、`web/metrics.csv`、`web/analysis.json` |
| 全景画质与语义稳定性 | 1 张 CC0 全景、18 朝向 × 9 条件＝162 视窗条件；3 查询，共 486 掩码 | `web/viewports.json` |
| 标注集压力测试 | 原测试集前 80 图 × 9 条件 × 3 提示 × 3 阈值＝6480 行；不是 6480 独立样本 | `web/robustness.json`、`web/robustness.csv` |
| 缺席类别误提示 | 80 图 × 9 条件 × 3 阈值＝2160 行 | `web/negatives.csv` |
| 呈现策略 | 填充、轮廓、20%/50% 显示占空比情景，共 8640 条派生统计 | `web/policies.csv` |

九条件：清晰；JPEG quality 60/30/10；GaussianBlur 半径 1/2/3；降至 128/64 像素后恢复。三阈值：0.3/0.5/0.7。三提示：类别名称、描述模板、固定同义表达。

主要结果：跨实验室 Pearson 约 .966，但 BUT 平均高 .322 分；80 图标注实验的清晰 IoU 约 .777，JPEG 10 约 .648，强模糊约 .599。更高阈值同时减少误叠加和目标召回；轮廓减少显示面积，但未验证用户是否更易理解。

## 5 数据来源与结论范围

- 评分及方向记录：Šimka 等，https://zenodo.org/records/10422786 。本包含原始评分表和公开参与者 1 的方向文件。数据包内声明 CC BY-NC-SA 4.0，保留 `data/Copyright.txt`；网页元数据曾标为 CC BY-SA，按包内非商业限制使用。
- 标注：PASCAL VOC2012，https://www.robots.ox.ac.uk/~vgg/projects/pascal/VOC/voc2012/ 。完整 VOC 未打包；预计算演示提供低分辨率样本及掩码，原图权利归原来源。
- 全景：Greg Zaal，Venice Sunset，https://polyhaven.com/a/venice_sunset ，CC0，缩小为 2048×1024。
- 模型：CIDAS/clipseg-rd64-refined，https://huggingface.co/CIDAS/clipseg-rd64-refined 。实际模型修订与环境见 `results/model_provenance.json`；权重不打包。

没有新增被试，未测量临场感、眩晕、认知负荷或真实任务效能。公开主观评分不对应 Venice 场景或 VOC 图像，不建立跨数据集的虚假相关。全景一致性以模型清晰预测为参照，不是准确率；汇总固定使用清晰预测非空的 42 个视窗查询。18 个视窗来自同一场景，不能外推为场景总体。

按需 20%/50% 是解析占空比情景，不是实际用户请求频率。帧间隔不是 motion-to-photon 延迟。分割实验是 256×256、单图单目标二元分割，非官方 VOC 多类 mIoU。基础平移使用循环平移，接缝可能影响上下文；不等同于真实头动视频。开放词汇模型预训练与 VOC 的重叠未知，不声称严格未见类别泛化。

52 个条目的原表 MOS 与逐人评分直接均值存在小差异，最大约 .046 分；保留原表，主分析使用复算值，成因未确认。所有预览 JPEG 单独编码，指标在保存预览前计算；PNG 为真实预测，未手工修改。

## 6 复现实验

仅查看网页不需要本节依赖。重算评分使用 Python 3.10+：

```sh
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\Scripts\activate
python -m pip install -r requirements-core.txt
python src/evaluate_experience.py --root .
python src/extract_trajectories.py --root .
```

完整模型实验推荐 CUDA GPU，先获取官方 VOC2012 并确认目录含 JPEGImages、SegmentationClass 和 ImageSets/Segmentation/val.txt：

```sh
python -m pip install -r requirements.txt
python src/experiment.py --data /path/to/VOCdevkit/VOC2012 --model CIDAS/clipseg-rd64-refined --out web --n 240
python src/analyze.py --web web
python src/robustness.py --data /path/to/VOCdevkit/VOC2012 --model CIDAS/clipseg-rd64-refined --base web/results.json --out web --n 80
python src/viewport_experiment.py --panorama web/panorama.jpg --model CIDAS/clipseg-rd64-refined --out web
python src/analyze_robustness.py --root .
python src/validate_results.py --root .
```

固定 seed=2026。模型默认从官方仓库加载；离线可将 `--model` 指向已下载的同版本权重。统计按原始图像/参与者重采样，不能按重复条件行独立抽样。重新计算会覆盖对应结果，此时原交付校验值变化是预期现象。

## 7 文件目录与交付检查

```text
ImmersiScope/
  start.command / start.bat / start.js / start.py
  README.md / 开始使用.txt / SHA256SUMS.json
  docs/实验报告.docx
  docs/演示与答辩指南.txt
  data/          原始评分、方向记录、版权说明
  src/           实验与分析源码
  web/           四个页面、脚本、真实结果、图像与掩码
  results/       统计汇总、环境、浏览器及交付检查记录
  screenshots/   本版本实际界面截图
  scripts/verify.js
```

校验原始交付文件与数据关系：

```sh
node scripts/verify.js
```

没有独立 Node 时，可在 macOS 使用 VS Code 自带环境：

```sh
ELECTRON_RUN_AS_NODE=1 "/Applications/Visual Studio Code.app/Contents/MacOS/Code" scripts/verify.js
```

交付检查覆盖启动、解压后运行、页面资源、桌面/移动布局、筛选与对比、全景交互、全屏、下载、无外网演示、数据规模/配对关系和文件 SHA256。详细结果见 `results/release_validation.json`。Chrome 无头验证使用 SwiftShader，功能检查不作为独占 GPU 的性能实验。

## 8 课堂演示与常见问题

推荐顺序：首页三项发现 → 全景浏览与日志 → 语义实验条件切换 → VOC 标注验证 → 呈现策略 → 公开评分详情 → 基础方法对照。

- 页面空白或 JSON 报错：用启动脚本打开 HTTP 地址，不用 file://。
- 地址端口不同：以终端打印地址为准，Node 启动器会自动避让占用端口。
- 全景不显示：查看页面错误，浏览器需要 WebGL；本版本已在 Chrome 中验证。
- 只见“清晰”参考而没有新查询：前端展示固定实验集合，任意新查询需重新运行模型脚本。
- 窗口关闭后打不开：再次运行启动脚本，并保持服务终端开启。

## 修改报告后重新生成（可选）

日常打开网页不需要 Python。报告生成脚本使用 Python 3.9+ 和 `requirements-report.txt` 中的依赖：

```bash
python -m pip install -r requirements-report.txt
python scripts/build_report.py
```

脚本读取本包实验结果和 `screenshots/` 图片，覆盖 `docs/实验报告.docx`。交付包内已包含生成好的报告。
