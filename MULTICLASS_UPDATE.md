# 🔄 多类别检测更新说明

## 更新日期
2024年

## 更新内容

本次更新将系统从**单类别检测**（仅enemy）升级为**双类别检测**（enemy + teammate）。

---

## ✅ 更新的文件

### 1. **核心配置**
- `utils/config.py`
  - 类别从 `['enemy']` 改为 `['enemy', 'teammate']`
  - nc从1改为2

### 2. **训练脚本**
- `train_model.py`
  - 自动从config读取类别配置
  - dataset.yaml动态生成类别映射

### 3. **转换脚本**
- `convert_labelme_to_yolo.py`
  - 默认支持 `['enemy', 'teammate']` 两个类别
  - 转换时显示支持的类别列表

### 4. **演示脚本（3个）**
- `demo_realtime.py` - 实时检测
  - **enemy = 红色边框**
  - **teammate = 绿色边框**
  - 标签显示类别名称

- `demo_screenshot.py` - 单图检测
  - 分别统计enemy和teammate数量
  - 详细信息显示类别

- `demo_video.py` - 视频检测
  - 分别统计两类目标
  - 视频上显示实时统计

### 5. **文档更新**
- `LABELING_GUIDE.md` - 标注指南
  - 更新标注流程说明双类别
  - 更新标注技巧和示例

- `README.md` - 项目说明
  - 标注部分更新为双类别
  - 扩展功能说明更新

- `QUICKSTART.md` - 快速开始
  - 标注流程更新为双类别

---

## 🎨 显示效果

### 实时检测窗口
```
游戏画面上会显示：
┌────────────────┐
│ enemy 0.94     │ ← 红色框
│                │
└────────────────┘

┌────────────────┐
│ teammate 0.87  │ ← 绿色框
│                │
└────────────────┘
```

### 类别映射
- **class_id = 0**: enemy（敌人）- 红色
- **class_id = 1**: teammate（队友）- 绿色

---

## 📝 使用说明

### 标注数据（labelme）
在labelme中标注时，输入两种标签：
1. **enemy** - 框选敌人（红名玩家）
2. **teammate** - 框选队友（绿名/蓝名玩家）

### 转换格式
```bash
python convert_labelme_to_yolo.py data/raw_screenshots/bright
```
脚本会自动识别并转换两种类别。

### 训练模型
```bash
python train_model.py
```
模型会同时学习检测enemy和teammate。

### 演示效果
```bash
python demo_realtime.py
```
- 敌人显示红色边框
- 队友显示绿色边框
- 按F9开始检测，F8退出

---

## 🔄 向后兼容性

### 已有数据
- ✅ **完全兼容**：已标注的enemy数据（class_id=0）无需修改
- ✅ **可混用**：可以继续用labelme标注新数据，旧数据保持不变
- ✅ **灵活扩展**：可以只标注enemy，也可以同时标注enemy和teammate

### 数据迁移
**不需要任何迁移操作！**

如果你已经有标注好的enemy数据：
1. 这些数据会自动被识别为class_id=0（enemy）
2. 新标注teammate数据会被分配为class_id=1
3. 训练时两种数据会同时使用

---

## 📊 训练建议

### 数据分布建议
- **Enemy数据**：至少100张
- **Teammate数据**：至少50张
- **同时包含两者的图片**：越多越好（帮助模型学习区分）

### 为什么要标注队友？
1. **减少误检**：避免将队友识别为敌人
2. **提升准确率**：模型学会区分红名和绿名
3. **实战价值**：实际应用中需要区分敌友

---

## 🎯 预期效果

训练完成后：
- ✅ 敌人识别准确率：90-95%
- ✅ 队友识别准确率：85-90%
- ✅ 误检率（将队友识别为敌人）：<5%

---

## 🔧 如果想扩展更多类别

修改 `utils/config.py`：
```python
DATASET_CONFIG = {
    'names': ['enemy', 'teammate', 'enemy_head'],  # 添加新类别
    'nc': 3,  # 更新类别数量
}
```

然后在 `demo_realtime.py` 中添加对应的颜色：
```python
class_colors = {
    0: (0, 0, 255),      # enemy - 红色
    1: (0, 255, 0),      # teammate - 绿色
    2: (255, 0, 255),    # enemy_head - 紫色
}
```

---

## 📚 相关文档

- [标注详细指南](LABELING_GUIDE.md)
- [快速开始](QUICKSTART.md)
- [项目说明](README.md)

---

**更新完成！现在可以开始标注双类别数据了！** ✅
