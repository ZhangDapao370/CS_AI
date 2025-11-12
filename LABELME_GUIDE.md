# labelme 标注指南（labelImg替代方案）

## 为什么使用labelme？

labelImg在新版Python中有兼容性问题会闪退，labelme更稳定。

---

## 📦 安装

```bash
# 卸载有问题的labelImg
pip uninstall labelImg -y

# 安装labelme
pip install labelme -i https://pypi.org/simple
```

---

## 🚀 快速开始

### 1. 启动labelme

```bash
labelme
```

### 2. 配置labelme

**首次使用配置**：

1. **打开图片目录**
   - 菜单：`File` → `Open Dir`
   - 选择：`data/raw_screenshots/bright`

2. **设置输出目录**
   - 菜单：`File` → `Change Output Dir`
   - 选择：`data/raw_screenshots/bright`（保存在相同目录）

3. **设置标签**
   - 菜单：`File` → `Change Save Dir`（可选）

---

## 🏷️ 标注流程

### 快捷键（比labelImg更方便）

| 快捷键 | 功能 |
|--------|------|
| `Ctrl+R` | 创建矩形框 ⭐ |
| `D` | 下一张图片 |
| `A` | 上一张图片 |
| `Ctrl+S` | 保存 |
| `Del` | 删除选中的框 |

### 标注步骤

1. **打开第一张图片**
   - `File` → `Open Dir` → 选择图片文件夹

2. **创建矩形框**
   - 按 `Ctrl+R` 或点击左侧 `Create Rectangle`
   - 拖拽框选敌人
   - 弹出对话框输入标签：`enemy`
   - 按回车确认

3. **保存**
   - `Ctrl+S` 自动保存为JSON文件

4. **下一张**
   - 按 `D` 切换到下一张图片

### 标注技巧

- ✅ 框要紧贴敌人边缘
- ✅ 包含完整的敌人
- ✅ 可以标注多个敌人
- ❌ 不标注模糊的
- ❌ 不标注被遮挡超过50%的

---

## 🔄 转换为YOLO格式

labelme保存的是JSON格式，需要转换为YOLO格式。

### 方法1: 使用转换脚本（推荐）

```bash
# 标注完成后运行
python convert_labelme_to_yolo.py data/raw_screenshots/bright
```

**输出**：
- 自动读取所有JSON文件
- 转换为YOLO txt格式
- 保存到 `data/labeled/labels/`

### 方法2: 批量转换多个目录

```bash
# 转换bright目录
python convert_labelme_to_yolo.py data/raw_screenshots/bright

# 转换dark目录
python convert_labelme_to_yolo.py data/raw_screenshots/dark
```

---

## 📁 文件结构

标注完成后：

```
data/raw_screenshots/bright/
├── frame_001.jpg
├── frame_001.json        ← labelme标注文件
├── frame_002.jpg
├── frame_002.json
└── ...

运行转换脚本后：

data/labeled/labels/
├── frame_001.txt         ← YOLO格式标注
├── frame_002.txt
└── ...
```

---

## 🎯 完整工作流程

### 1. 标注100张图片

```bash
# 启动labelme
labelme

# 打开目录：data/raw_screenshots/bright
# 开始标注...
# 按 Ctrl+R 创建框 → 输入 enemy → 按 D 下一张
```

### 2. 转换为YOLO格式

```bash
# 转换bright目录
python convert_labelme_to_yolo.py data/raw_screenshots/bright

# 如果标注了dark目录也转换
python convert_labelme_to_yolo.py data/raw_screenshots/dark
```

### 3. 整理数据

```bash
python organize_data.py
```

### 4. 训练模型

```bash
python train_model.py
```

---

## ⚡ 提示和技巧

### 1. 快速标注

第一次输入 `enemy` 后，labelme会记住，之后创建框时：
- 直接按回车使用上次的标签
- 不用每次都输入

### 2. 批量处理

可以一次性标注多张，labelme会自动保存JSON。

### 3. 检查标注

重新打开labelme，可以看到之前的标注，可以修改。

### 4. 删除错误标注

- 点击框选中
- 按 `Del` 键删除

---

## 🔍 验证转换结果

转换后验证：

```bash
# 运行数据整理脚本
python organize_data.py

# 应该看到：
# ✓ 已复制 100 张标注图片
# ✓ 所有数据配对正确
```

---

## 🆚 labelme vs labelImg 对比

| 特性 | labelme | labelImg |
|------|---------|----------|
| **稳定性** | ✅ 稳定 | ❌ 闪退 |
| **支持格式** | JSON | XML/YOLO |
| **界面** | 现代化 | 传统 |
| **快捷键** | Ctrl+R | W |
| **维护** | 活跃 | 较少更新 |
| **转换** | 需要脚本 | 直接YOLO |

---

## 🐛 常见问题

### Q1: labelme窗口显示异常？
**A**: 尝试重启labelme或调整窗口大小

### Q2: 找不到之前的标注？
**A**: 检查JSON文件是否在图片同目录

### Q3: 转换脚本报错？
**A**:
- 确认JSON文件格式正确
- 检查图片尺寸信息是否完整

### Q4: 想回到labelImg？
**A**: 使用方案2或3（见下文）

---

## 📝 JSON格式示例

labelme保存的JSON格式：

```json
{
  "version": "5.0.0",
  "flags": {},
  "shapes": [
    {
      "label": "enemy",
      "points": [
        [100, 200],
        [300, 400]
      ],
      "shape_type": "rectangle"
    }
  ],
  "imagePath": "frame_001.jpg",
  "imageWidth": 1920,
  "imageHeight": 1080
}
```

转换为YOLO格式（frame_001.txt）：

```
0 0.520833 0.555556 0.104167 0.185185
```

---

## 🎉 优势

使用labelme的好处：
- ✅ **更稳定**，不会闪退
- ✅ **界面友好**，操作简单
- ✅ **自动保存**，不怕丢失
- ✅ **支持多种标注**（多边形、点等）
- ✅ **持续维护**

---

**现在开始使用labelme标注吧！** 🚀

有问题随时查看本指南或运行转换脚本。
