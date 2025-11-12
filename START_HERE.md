# 🎯 从这里开始！

欢迎使用FPS游戏AI辅助系统（学术研究版）

---

## ⚡ 只需3步开始

### ✅ **步骤1: 安装缺失依赖**

你的测试显示缺少keyboard库，运行：

```bash
pip install keyboard -i https://pypi.org/simple
```

然后重新验证：
```bash
python test_environment.py
```

应该看到**所有测试通过** ✓

---

### 📸 **步骤2: 采集游戏数据（30分钟）**

```bash
python data_collector.py
```

**操作**：
1. 启动你的单机FPS游戏
2. 回到脚本，按 `F9` 开始采集
3. 正常游戏30分钟
4. 采集到500张左右，按 `F10` 暂停
5. 按 `ESC` 退出

---

### 🏷️ **步骤3: 标注100张（1-2小时）**

```bash
# 安装标注工具
pip install labelme -i https://pypi.org/simple

# 启动标注
labelme
```

**配置**：
1. `File` → `Open Dir` → 选择 `data/raw_screenshots/bright`
2. labelme会自动在图片同目录保存JSON文件

**标注**：
- 按 `Ctrl+R` 创建框
- 输入标签 `enemy`（第一次后会记住）
- 按 `D` 下一张

**目标**: 标注100张清晰的

---

## 🎉 然后就能看到效果了！

标注完100张后：

```bash
# 转换格式
python convert_labelme_to_yolo.py data/raw_screenshots/bright

# 整理数据
python organize_data.py

# 训练模型（30分钟，GPU自动）
python train_model.py

# 🎮 实时演示！
python demo_realtime.py
```

按 `F9` 开始检测，你会看到：
- ✅ 敌人被红框自动标注
- ✅ 显示置信度 "enemy 0.94"
- ✅ 实时FPS统计

**这就是AI自动识别敌人的效果！**

---

## 📚 详细文档

- **5分钟了解项目** → [README.md](README.md)
- **完整流程（5步）** → [QUICKSTART.md](QUICKSTART.md)
- **标注详细教程** → [LABELING_GUIDE.md](LABELING_GUIDE.md)
- **演示脚本使用** → [DEMO_GUIDE.md](DEMO_GUIDE.md)
- **项目总结** → [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

---

## 🎯 最终效果预览

训练完成后运行实时检测：

```
┌─────────────────────────────────────┐
│ Status: DETECTING      FPS: 62.5    │
│ Total Detections: 127               │
├─────────────────────────────────────┤
│          游戏画面                    │
│                                     │
│    ┌──────────────┐                │
│    │ enemy 0.94   │ ← AI自动标注   │
│    │              │                │
│    └──────────────┘                │
│                                     │
│            ┌─────────┐             │
│            │enemy 0.87│            │
│            └─────────┘             │
└─────────────────────────────────────┘
```

**就是这么简单！AI自动找到并标注敌人位置！**

---

## ⏱️ 时间规划

| 任务 | 时间 | 状态 |
|------|------|------|
| 安装依赖 | 5分钟 | ⏭ |
| 数据采集 | 30分钟 | ⏭ |
| 标注100张 | 1-2小时 | ⏭ |
| 训练模型 | 30分钟 | ⏭ |
| 主动学习 | 10分钟 | ⏭ |
| 标注150张 | 1-2小时 | ⏭ |
| 最终训练 | 30分钟 | ⏭ |
| **总计** | **4-6小时** | 得到生产级模型 ✓ |

---

## 🤔 常见问题

**Q: 我需要什么基础？**
A: 基本的Python使用，其他都有详细教程

**Q: 必须标注很多数据吗？**
A: 使用主动学习，100+150=250张就够了

**Q: 训练需要多久？**
A: RTX 4070，30分钟左右

**Q: 效果好吗？**
A: 主动学习方案可达90-95%准确率

**Q: 只能用于CS:GO吗？**
A: 可以用于任何FPS游戏（单机）

---

## 🎓 学术声明

⚠️ **重要**: 本项目仅用于：
- ✅ 单机游戏AI研究
- ✅ 计算机视觉学习
- ✅ 深度学习实践

❌ **严禁用于**：
- 联机/多人游戏
- 商业用途
- 破坏游戏平衡

---

## 🚀 现在开始吧！

```bash
# 第一步
pip install keyboard -i https://pypi.org/simple
python test_environment.py

# 第二步
python data_collector.py

# 然后按照上面的流程继续...
```

**祝你研究顺利！有问题查看对应文档 📖**

---

**提示**: 如果想快速体验效果，可以先标注50张快速训练看看，效果不错再继续！
