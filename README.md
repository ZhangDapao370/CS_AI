# CS_AI - FPS游戏AI辅助系统（学术研究项目）

## 项目简介

这是一个基于纯视觉方案的FPS游戏AI辅助系统，采用**主动学习**策略，减少数据标注工作量。

**⚠️ 重要声明**：本项目仅用于单机游戏的AI训练研究和教育目的，严禁用于联机游戏或商业用途。

---

## 技术栈

- **屏幕捕获**: mss (高性能截图)
- **目标检测**: YOLOv8 (Ultralytics)
- **图像处理**: OpenCV, Pillow
- **深度学习**: PyTorch (GPU加速)
- **数据标注**: labelme

---

## 项目结构

```
CS_AI/
├── data_collector.py              # 数据采集主程序
├── organize_data.py               # 数据整理脚本
├── train_model.py                 # 模型训练脚本
├── active_learning.py             # 主动学习筛选脚本
├── LABELING_GUIDE.md              # 标注详细指南
├── README.md                      # 本文件
│
├── modules/                       # 核心模块
│   ├── screen_capture.py          # 屏幕捕获
│   └── frame_analyzer.py          # 帧分析（去重/分类）
│
├── utils/                         # 工具
│   └── config.py                  # 配置文件
│
└── data/                          # 数据目录
    ├── raw_screenshots/           # 原始截图
    │   ├── bright/                # 明亮场景
    │   └── dark/                  # 黑暗场景
    ├── labeled/                   # 标注数据
    │   ├── images/                # 标注的图片
    │   ├── labels/                # YOLO格式标签
    │   └── classes.txt            # 类别文件
    ├── active_learning/           # 主动学习筛选的样本
    └── models/                    # 训练好的模型
```

---

## 快速开始

### 1️⃣ 数据采集（30-40分钟）

启动游戏，运行采集脚本：

```bash
python data_collector.py
```

**操作说明**：
- `F9` - 开始/继续采集
- `F10` - 暂停采集
- `ESC` - 退出程序

**目标**：收集 500-800 张游戏截图

---

### 2️⃣ 初次标注（1-2小时）

**安装标注工具**：
```bash
pip install labelme -i https://pypi.org/simple
```

**启动标注**：
```bash
labelme
```

**配置labelme**：
1. `File` → `Open Dir` → 选择 `data/raw_screenshots/bright` 或 `dark`
2. labelme会自动在图片同目录保存JSON文件
3. 开始标注（快捷键 `Ctrl+R` 创建框，`D` 下一张）
4. 输入标签：
   - 敌人：`enemy`
   - 队友：`teammate`

**目标**：标注 50-100 张最清晰的图片（尽量包含敌人和队友）

**详细标注指南**：查看 [LABELING_GUIDE.md](LABELING_GUIDE.md)

---

### 3️⃣ 转换和整理数据

标注完成后，先转换格式再整理：

```bash
# 转换labelme JSON为YOLO格式
python convert_labelme_to_yolo.py data/raw_screenshots/bright

# 整理数据到训练目录
python organize_data.py
```

这会将标注的图片复制到 `data/labeled/images/`，并验证数据完整性。

---

### 4️⃣ 训练第一版模型（30分钟-1小时）

```bash
python train_model.py
```

训练完成后会显示：
- 模型性能指标（mAP, Precision, Recall）
- 模型保存路径

---

### 5️⃣ 主动学习筛选（10分钟）

使用训练好的模型，自动筛选"不确定"样本：

```bash
python active_learning.py
```

脚本会：
1. 用模型预测所有未标注图片
2. 筛选出最不确定的 150 张样本
3. 保存到 `data/active_learning/` 目录
4. 生成筛选报告

**不确定性类型**：
- `low_confidence`: 模型置信度低
- `high_overlap`: 多目标重叠
- `edge_case`: 目标在图像边缘
- `no_detection`: 未检测到目标（可能漏检）

---

### 6️⃣ 标注难样本（1-2小时）

使用labelme标注 `data/active_learning/` 中的难样本：

```bash
labelme
```

1. `File` → `Open Dir` → `data/active_learning/`
2. 标注这些难样本（`Ctrl+R` 创建框，输入`enemy`）

---

### 7️⃣ 重新训练最终模型

完成难样本标注后：

```bash
# 转换格式
python convert_labelme_to_yolo.py data/active_learning

# 整理新标注的数据
python organize_data.py

# 重新训练
python train_model.py
```

最终模型性能会显著提升！

---

## 配置参数

所有配置在 `utils/config.py` 中，可根据需要调整：

### 采集配置
```python
'frame_interval': 10,              # 每10帧保存一次
'similarity_threshold': 0.95,      # 相似度阈值（去重）
'brightness_threshold': 100,       # 场景分类阈值
```

### 训练配置
```python
'epochs': 50,                       # 训练轮数
'batch_size': 16,                   # 批次大小
'img_size': 640,                    # 图片尺寸
'lr0': 0.01,                        # 学习率
```

### 主动学习配置
```python
'initial_samples': 100,            # 初次标注数量
'active_samples': 150,             # 主动学习标注数量
'confidence_threshold': 0.3,       # 低置信度阈值
```

---

## 常见问题

### Q1: 数据采集时FPS很低？
A: 降低 `DISPLAY_CONFIG['preview_scale']` 或设置 `show_preview: False`

### Q2: 训练时显存不足？
A: 降低 `batch_size`（如改为8或4）

### Q3: labelme找不到之前的标注？
A: JSON文件应该和图片在同一目录，labelme会自动加载

### Q4: 模型性能不好？
A:
- 增加标注数量（200-300张）
- 确保标注质量（框要准确）
- 覆盖更多场景（不同距离、姿态、光照）

### Q5: 如何测试模型？
A: 使用以下代码快速测试：

```python
from ultralytics import YOLO
model = YOLO('data/models/train_xxx/weights/best.pt')
results = model('test_image.jpg')
results[0].show()
```

---

## 性能优化建议

### 数据质量
- ✅ 标注框紧贴目标
- ✅ 覆盖多样化场景
- ✅ 避免标注模糊图片

### 训练优化
- 使用数据增强（已在config中配置）
- 适当增加训练轮数（50-100）
- 使用迁移学习（YOLOv8预训练模型）

### 主动学习
- 先标注100张训练初步模型
- 用主动学习筛选难样本
- 迭代2-3次可达最佳效果

---

## 下一步扩展

完成基础训练后，可以扩展功能：

1. **瞄准控制模块** - 将检测结果转换为鼠标移动
2. **轨迹平滑** - 贝塞尔曲线模拟人类移动
3. **性能优化** - TensorRT加速推理
4. **更细粒度检测** - 检测头部、身体部位（已支持双类别：enemy/teammate）

---

## 学术参考

本项目涉及的关键技术：

- **目标检测**: [YOLOv8 Paper](https://github.com/ultralytics/ultralytics)
- **主动学习**: Settles, B. (2009). Active Learning Literature Survey
- **数据增强**: [Albumentations](https://albumentations.ai/)

---

## 许可声明

本项目仅供学术研究和教育使用。严禁将其用于：
- ❌ 任何联机/多人游戏
- ❌ 商业用途或销售
- ❌ 破坏游戏平衡的行为

违反上述规定可能触犯相关法律法规。

---

## 联系方式

如有技术问题，请参考：
- YOLOv8官方文档：https://docs.ultralytics.com/
- OpenCV文档：https://docs.opencv.org/

---

**祝你研究顺利！🎓**
