# 📝 文档更新日志

## 2024年更新：labelImg → labelme

由于labelImg在新版Python中存在兼容性问题（滚动时闪退），所有文档已更新为使用labelme。

---

## 📋 更新的文件清单

### ✅ **核心文档（已更新）**

1. **[LABELING_GUIDE.md](LABELING_GUIDE.md)** - 标注指南
   - 完全重写为labelme教程
   - 添加JSON转YOLO格式说明
   - 更新所有快捷键（`Ctrl+R` 替代 `W`）

2. **[README.md](README.md)** - 项目说明
   - 技术栈：labelImg → labelme
   - 标注流程：添加转换步骤
   - 常见问题：更新Q3

3. **[QUICKSTART.md](QUICKSTART.md)** - 快速开始
   - 步骤2：标注工具更新
   - 步骤3：添加格式转换步骤

4. **[START_HERE.md](START_HERE.md)** - 入门指南
   - 步骤3：标注流程更新
   - 添加convert_labelme_to_yolo步骤

5. **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - 项目总结
   - 阶段3：标注流程更新

---

### ✅ **新增文件**

6. **[LABELME_GUIDE.md](LABELME_GUIDE.md)** - labelme详细教程
   - labelme使用方法
   - JSON格式说明
   - 完整工作流程

7. **[convert_labelme_to_yolo.py](convert_labelme_to_yolo.py)** - 格式转换脚本
   - JSON → YOLO txt转换
   - 自动处理多个文件
   - 验证和报告功能

8. **[FIX_LABELIMG.md](FIX_LABELIMG.md)** - labelImg修复方案（备选）
   - 方案2：降级版本
   - 方案3：手动修复源码
   - 对比和建议

---

## 🔄 关键变化

### **标注工具**
| 项目 | 旧版本 | 新版本 |
|------|--------|--------|
| **工具** | labelImg | **labelme** |
| **安装** | `pip install labelImg` | `pip install labelme` |
| **格式** | 直接YOLO | **JSON（需转换）** |
| **快捷键** | `W` 创建框 | `Ctrl+R` 创建框 |

### **工作流程**
```
旧流程：
标注(labelImg) → 整理(organize_data.py) → 训练

新流程：
标注(labelme) → 转换(convert_labelme_to_yolo.py) → 整理(organize_data.py) → 训练
```

---

## 💡 为什么更换？

### **labelImg的问题**
- ❌ 在新版Python中闪退
- ❌ 滚动时类型错误
- ❌ 维护不活跃

### **labelme的优势**
- ✅ 稳定，不闪退
- ✅ 持续维护
- ✅ 界面友好
- ✅ 功能更强大
- ✅ 自动保存

---

## 📚 使用建议

### **新用户**
直接使用labelme，按照更新后的文档操作即可。

### **已使用labelImg的用户**
如果labelImg能正常使用，可以继续用。但如果遇到闪退，建议：

1. **切换到labelme**（推荐）
   ```bash
   pip uninstall labelImg -y
   pip install labelme -i https://pypi.org/simple
   ```

2. **或修复labelImg**
   查看 [FIX_LABELIMG.md](FIX_LABELIMG.md)

---

## 🎯 快速开始（新流程）

```bash
# 1. 安装labelme
pip install labelme -i https://pypi.org/simple

# 2. 标注数据
labelme
# File → Open Dir → 选择图片目录
# Ctrl+R 创建框 → 输入 enemy → D 下一张

# 3. 转换格式
python convert_labelme_to_yolo.py data/raw_screenshots/bright

# 4. 整理数据
python organize_data.py

# 5. 训练模型
python train_model.py
```

---

## ❓ 常见问题

### Q: 我已经用labelImg标注了一些数据，怎么办？
**A**: 没关系！已标注的YOLO格式数据仍然可用，新数据用labelme标注即可。

### Q: 转换脚本会删除JSON文件吗？
**A**: 不会，JSON文件会保留，只是复制转换为txt格式。

### Q: 可以混用labelImg和labelme吗？
**A**: 可以，最终都转换为YOLO格式，训练时没有区别。

### Q: labelme比labelImg慢吗？
**A**: labelme功能更多，但标注速度相似。熟练后5-10秒/张。

---

## 🔍 文档检查清单

- [x] LABELING_GUIDE.md - 完全重写
- [x] README.md - 更新标注流程
- [x] QUICKSTART.md - 添加转换步骤
- [x] START_HERE.md - 更新快速开始
- [x] PROJECT_SUMMARY.md - 更新阶段说明
- [x] LABELME_GUIDE.md - 新增详细教程
- [x] convert_labelme_to_yolo.py - 新增转换脚本
- [x] FIX_LABELIMG.md - 新增修复方案（备选）
- [x] UPDATES.md - 本文件

---

## 📅 更新日期

**2024年** - labelme迁移完成

---

**所有文档已更新完毕，可以直接使用labelme进行标注！** ✅
