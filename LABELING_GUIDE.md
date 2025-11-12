# 数据标注指南

## 1. 安装labelme工具

labelme是一个稳定的图形化标注工具，支持多种格式。

### 安装命令
```bash
# 确保在CSAI环境中
conda activate CSAI

# 安装labelme
pip install labelme -i https://pypi.org/simple
```

### 启动labelme
```bash
labelme
```

---

## 2. 配置labelme

### 第一次启动配置

1. **打开图片目录**
   - 菜单：`File` → `Open Dir`
   - 选择 `CS_AI/data/raw_screenshots/bright` 或 `dark` 文件夹

2. **设置输出目录（可选）**
   - 菜单：`File` → `Change Output Dir`
   - 选择 `CS_AI/data/raw_screenshots/bright`（保存在相同目录）

**注意**：labelme会自动在图片同目录保存JSON文件，后续用脚本转换为YOLO格式。

---

## 3. 标注流程

### 快捷键（重要！）
| 快捷键 | 功能 |
|--------|------|
| `Ctrl+R` | 创建矩形框 ⭐ |
| `D` | 下一张图片 |
| `A` | 上一张图片 |
| `Ctrl+S` | 保存当前标注 |
| `Del` | 删除选中的框 |

### 标注步骤

1. **打开第一张图片**
   - `File` → `Open Dir` → 选择图片文件夹

2. **开始标注（双类别）**
   - 按 `Ctrl+R` 键（或点击左侧 `Create Rectangle`）
   - 用鼠标拖拽框选目标
   - 弹出对话框输入标签：
     - 敌人：输入 `enemy`
     - 队友：输入 `teammate`
   - 按回车确认
   - `Ctrl+S` 保存（通常会自动保存）

3. **标注技巧**
   - ✅ **框要紧贴目标边缘**（不要留太多空白）
   - ✅ **包含整个人物**（头部到脚部）
   - ✅ **一张图可以标注多个目标**（敌人+队友）
   - ✅ **区分敌人和队友**（敌人=enemy，队友=teammate）
   - ❌ **不标注模糊的目标**（太远或运动模糊）
   - ❌ **不标注被遮挡超过50%的目标**

4. **继续下一张**
   - 按 `D` 键切换到下一张图片
   - 重复标注流程

**提示**：
- 第一次输入 `enemy` 和 `teammate` 后，labelme会记住这两个标签
- 创建框时可以直接从下拉菜单选择，或输入标签名的首字母快速选择

---

## 4. 标注质量检查

### 好的标注示例
```
✓ 框紧贴人物轮廓
✓ 包含完整的人物模型
✓ 多个目标都标注（敌人+队友）
✓ 标签正确（enemy / teammate）
✓ 区分清晰（红名=enemy，绿名=teammate）
```

### 常见错误
```
✗ 框太大（包含大量背景）
✗ 框太小（只标注了头部或身体一部分）
✗ 漏标（图中有目标但没标注）
✗ 错标（把队友标为enemy，或把敌人标为teammate）
✗ 标签拼写错误（Teammate ≠ teammate）
```

---

## 5. 标注数量建议

### 阶段1：初次标注（100张）
- 优先标注**清晰、正面、全身**的人物
- 覆盖不同距离（近、中、远）
- 覆盖不同姿态（站、蹲、跳跃）
- 覆盖不同场景（室内、室外、明暗）
- **尽量同时包含敌人和队友**（帮助模型区分两者）

### 标注时间估算
- 熟练后：**5-10秒/张**（如果目标明显）
- 双类别标注：**8-15秒/张**（需要区分敌友）
- 100张大约需要：**30-90分钟**

---

## 6. 转换为YOLO格式

labelme保存的是JSON格式，需要转换为YOLO格式用于训练。

### 使用转换脚本

标注完成后，运行转换脚本：

```bash
# 转换bright目录的标注
python convert_labelme_to_yolo.py data/raw_screenshots/bright

# 如果也标注了dark目录
python convert_labelme_to_yolo.py data/raw_screenshots/dark
```

**输出**：
- 自动读取所有JSON文件
- 转换为YOLO txt格式
- 保存到 `data/labeled/labels/`

---

## 7. 整理标注数据

转换完成后，运行整理脚本：

```bash
python organize_data.py
```

**功能**：
- 将标注的图片复制到 `data/labeled/images/`
- 验证图片和标签是否配对
- 生成统计报告

---

## 8. 验证标注数据

整理脚本会自动验证，你也可以单独验证：

```python
# verify_labels.py
from pathlib import Path

def verify_labels():
    """验证标注数据完整性"""
    images_dir = Path("data/labeled/images")
    labels_dir = Path("data/labeled/labels")

    images = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png"))
    labels = list(labels_dir.glob("*.txt"))

    print("="*60)
    print("数据验证报告")
    print("="*60)
    print(f"图片数量: {len(images)}")
    print(f"标签数量: {len(labels)}")

    # 检查配对
    image_stems = {img.stem for img in images}
    label_stems = {lbl.stem for lbl in labels}

    missing_labels = image_stems - label_stems
    missing_images = label_stems - image_stems

    if missing_labels:
        print(f"\n⚠ 警告：{len(missing_labels)} 张图片没有标签")

    if missing_images:
        print(f"\n⚠ 警告：{len(missing_images)} 个标签没有对应图片")

    if not missing_labels and not missing_images:
        print("\n✓ 所有数据配对正确！")

    print("="*60)

if __name__ == "__main__":
    verify_labels()
```

---

## 9. 文件结构说明

### 标注过程中
```
data/raw_screenshots/bright/
├── frame_001.jpg
├── frame_001.json        ← labelme标注文件
├── frame_002.jpg
├── frame_002.json
└── ...
```

### 转换后
```
data/labeled/labels/
├── frame_001.txt         ← YOLO格式标注
├── frame_002.txt
└── ...

data/labeled/images/
├── frame_001.jpg         ← 对应的图片
├── frame_002.jpg
└── ...
```

---

## 10. YOLO标签格式说明

每个`.txt`标签文件格式：
```
<class_id> <x_center> <y_center> <width> <height>
```

- `class_id`: 类别ID（enemy是0）
- `x_center, y_center`: 边界框中心点（归一化到0-1）
- `width, height`: 边界框宽高（归一化到0-1）

示例：
```
0 0.516 0.487 0.123 0.456
0 0.823 0.312 0.098 0.234
```
表示图中有2个敌人。

---

## 11. 完整工作流程

```bash
# 1. 启动labelme标注
labelme

# 2. 打开图片目录，开始标注100张
#    Ctrl+R 创建框 → 输入 enemy → D 下一张

# 3. 转换为YOLO格式
python convert_labelme_to_yolo.py data/raw_screenshots/bright

# 4. 整理数据
python organize_data.py

# 5. 训练模型
python train_model.py

# 6. 主动学习筛选难样本
python active_learning.py

# 7. 标注筛选出的难样本
labelme  # 打开 data/active_learning/

# 8. 再次转换和整理
python convert_labelme_to_yolo.py data/active_learning
python organize_data.py

# 9. 最终训练
python train_model.py
```

---

## 12. 常见问题

### Q1: labelme窗口显示异常？
**A**: 重启labelme或调整窗口大小

### Q2: 找不到之前的标注？
**A**: JSON文件应该和图片在同一目录

### Q3: 转换脚本报错？
**A**:
- 确认JSON文件格式正确
- 检查图片尺寸信息是否完整

### Q4: 每次都要输入enemy很麻烦？
**A**: 第一次输入后，labelme会记住，之后直接按回车

---

## 13. 优势

使用labelme的好处：
- ✅ **稳定**，不会闪退
- ✅ **界面友好**，操作简单
- ✅ **自动保存**，不怕丢失
- ✅ **支持多种标注**（多边形、点等）
- ✅ **持续维护**

---

## 14. 下一步

标注100张后，可以开始训练第一版模型：
```bash
python train_model.py
```

训练完成后，使用主动学习筛选难样本：
```bash
python active_learning.py
```

继续标注筛选出的难样本，最终训练出高质量模型！

---

**详细的labelme使用教程**: [LABELME_GUIDE.md](LABELME_GUIDE.md)
