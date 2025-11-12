# 快速开始指南

## 🎯 5步完成主动学习训练

---

## 步骤0️⃣: 验证环境（首次运行）

```bash
python test_environment.py
```

**预期输出**：所有测试通过 ✓

如果有错误，根据提示安装缺失依赖。

---

## 步骤1️⃣: 采集游戏截图（30分钟）

### 启动采集器
```bash
python data_collector.py
```

### 操作流程
1. 启动你的单机FPS游戏（如CS:GO离线模式）
2. 进入游戏后按 **F9** 开始采集
3. 正常游戏，脚本会自动截图并去重
4. 采集500张左右按 **F10** 暂停
5. 按 **ESC** 退出

### 实时预览
- 左上角会显示采集状态
- 已保存/跳过的帧数统计
- 当前FPS

**目标**: 500-800张截图

---

## 步骤2️⃣: 标注100张图片（1-2小时）

### 2.1 启动标注工具
```bash
labelme
```

### 2.2 配置labelme
1. 菜单：`File` → `Open Dir` → 选择 `CS_AI/data/raw_screenshots/bright`
2. labelme会自动在图片同目录保存JSON文件

### 2.3 开始标注

**快捷键**：
- `Ctrl+R` - 创建矩形框 ⭐
- `D` - 下一张
- `A` - 上一张
- `Ctrl+S` - 保存

**标注流程（双类别）**：
1. 按 `Ctrl+R`，拖拽框选目标
2. 输入标签：
   - 敌人：输入 "enemy"
   - 队友：输入 "teammate"
3. 第一次输入后，labelme会记住这两个标签
4. 按 `D` 下一张

**标注原则**：
- ✅ 框紧贴人物边缘
- ✅ 包含完整身体
- ✅ 区分敌人和队友（敌人=enemy，队友=teammate）
- ✅ 多个目标都要标注
- ❌ 跳过模糊/遮挡的

**目标**: 100张清晰标注（尽量包含敌人+队友）

---

## 步骤3️⃣: 转换+整理数据 + 训练模型（1小时）

### 3.1 转换labelme格式为YOLO
```bash
python convert_labelme_to_yolo.py data/raw_screenshots/bright
```

### 3.2 整理标注数据
```bash
python organize_data.py
```

**输出**：
- 已复制 100 张标注图片 ✓
- 所有数据配对正确 ✓

### 3.3 训练第一版模型
```bash
python train_model.py
```

**训练过程**：
- 自动使用GPU加速
- 显示训练进度条
- 大约需要30分钟（取决于GPU）

**输出示例**：
```
✓ 训练完成！
最佳模型: data/models/train_xxx/weights/best.pt
mAP50: 0.856
Precision: 0.823
Recall: 0.791
```

---

## 步骤4️⃣: 主动学习筛选（10分钟）

```bash
python active_learning.py
```

**脚本自动完成**：
1. 加载训练好的模型
2. 预测所有未标注图片
3. 筛选150张最不确定的样本
4. 保存到 `data/active_learning/`

**输出**：
```
找到 687 张不确定样本
选择 150 张最不确定的样本
输出目录: data/active_learning

不确定性类型分布:
  low_confidence: 87 张
  high_overlap: 34 张
  edge_case: 29 张
```

---

## 步骤5️⃣: 标注难样本 + 最终训练（2小时）

### 5.1 标注主动学习筛选的样本

```bash
labelImg
```

1. **Open Dir** → `data/active_learning/`
2. **Change Save Dir** → `data/labeled/labels/`
3. 标注这150张难样本

**这次标注更快！** 因为是模型筛选的关键样本

### 5.2 重新整理数据
```bash
python organize_data.py
```

### 5.3 最终训练
```bash
python train_model.py
```

**预期提升**：
- mAP50: 0.856 → 0.92+ ⬆
- 更好的泛化能力

---

## 🎉 完成！

你现在有了一个高质量的敌人检测模型！

### 测试模型

```python
from ultralytics import YOLO

# 加载模型
model = YOLO('data/models/train_xxx/weights/best.pt')

# 预测图片
results = model('test_image.jpg')

# 显示结果
results[0].show()

# 获取检测框
boxes = results[0].boxes
for box in boxes:
    print(f"置信度: {box.conf[0]:.2f}")
    print(f"位置: {box.xyxy[0]}")
```

---

## 📊 标注进度参考

| 阶段 | 标注数量 | 累计 | 预期mAP50 |
|------|---------|------|----------|
| 初次标注 | 100 | 100 | 0.75-0.85 |
| 主动学习 | 150 | 250 | 0.90-0.95 |
| 再次迭代（可选）| 100 | 350 | 0.95+ |

---

## ⚡ 时间线

| 任务 | 时间 | 说明 |
|------|------|------|
| 数据采集 | 30分钟 | 游戏时自动采集 |
| 初次标注 | 1-2小时 | 100张 |
| 训练模型 | 30分钟 | GPU自动训练 |
| 主动学习 | 10分钟 | 自动筛选 |
| 标注难样本 | 1-2小时 | 150张 |
| 最终训练 | 30分钟 | GPU自动训练 |
| **总计** | **4-6小时** | 得到生产级模型 |

---

## 🔧 常见问题

### Q: 标注工具找不到图片？
A: 确保在labelImg中正确选择了目录，且格式切换为YOLO

### Q: 训练时显存不足？
A: 编辑 `utils/config.py`，降低 `batch_size`（如改为8）

### Q: 模型效果不好？
A:
1. 检查标注质量（框是否准确）
2. 增加标注数量到200-300张
3. 确保覆盖多种场景（远近、明暗）

### Q: 如何修改采集参数？
A: 编辑 `utils/config.py` 中的 `CAPTURE_CONFIG`

---

## 📚 详细文档

- [完整README](README.md) - 项目详细说明
- [标注指南](LABELING_GUIDE.md) - 标注详细教程
- [配置文件](utils/config.py) - 所有可调参数

---

**祝你训练顺利！有问题查看README或相关文档 📖**
