# 修复labelImg闪退的其他方案

如果你更喜欢使用labelImg，这里有2个额外的修复方案。

---

## 🔧 方案2: 降级到稳定版本

### 卸载当前版本

```bash
pip uninstall labelImg -y
```

### 安装稳定版本

```bash
# 安装1.8.6版本（已知稳定）
pip install labelImg==1.8.6 -i https://pypi.org/simple
```

### 测试

```bash
labelImg
```

如果还是闪退，尝试方案3。

---

## 🛠️ 方案3: 手动修复源码

这个方案直接修复bug。

### 1. 找到labelImg安装位置

```bash
python -c "import labelImg; import os; print(os.path.dirname(labelImg.__file__))"
```

会输出类似：
```
C:\Users\Administrator\.conda\envs\CSAI\lib\site-packages\labelImg
```

### 2. 编辑labelImg.py

打开 `labelImg.py` 文件，找到第965行左右：

**原代码**（有bug）：
```python
def scroll_request(self, delta, orientation):
    units = - delta / (8 * 15)
    bar = self.scroll_bars[orientation]
    bar.setValue(bar.value() + bar.singleStep() * units)
```

**修复后**（强制转换为int）：
```python
def scroll_request(self, delta, orientation):
    units = - delta / (8 * 15)
    bar = self.scroll_bars[orientation]
    bar.setValue(int(bar.value() + bar.singleStep() * units))  # 添加 int()
```

### 3. 保存并测试

```bash
labelImg
```

应该不会再闪退了。

---

## 🎯 推荐方案对比

| 方案 | 优点 | 缺点 | 推荐度 |
|------|------|------|--------|
| **方案1: labelme** | ✅ 稳定<br>✅ 简单<br>✅ 无需修复 | 需要转换脚本 | ⭐⭐⭐⭐⭐ |
| **方案2: 降级** | ✅ 简单 | 可能还是闪退 | ⭐⭐⭐ |
| **方案3: 修复** | ✅ 彻底解决 | 需要改代码 | ⭐⭐⭐⭐ |

---

## 💡 我的建议

### **如果你是新手** → 使用方案1（labelme）
- 最简单，最稳定
- 我已经提供了转换脚本
- 界面更友好

### **如果你习惯labelImg** → 使用方案3（修复源码）
- 彻底解决问题
- 继续用熟悉的工具
- 只需改一行代码

### **如果想快速尝试** → 使用方案2（降级）
- 最快的方法
- 可能不稳定

---

## 🚀 快速决策

```bash
# 方案1: labelme（推荐）
pip uninstall labelImg -y
pip install labelme -i https://pypi.org/simple
labelme
# 然后查看 LABELME_GUIDE.md

# 方案2: 降级labelImg
pip uninstall labelImg -y
pip install labelImg==1.8.6 -i https://pypi.org/simple
labelImg

# 方案3: 修复labelImg
# 找到labelImg.py文件
python -c "import labelImg; import os; print(os.path.dirname(labelImg.__file__))"
# 用编辑器打开，修改第965行，添加int()
```

---

## ❓ 还是不行？

如果所有方案都失败，还有最后的办法：

### 使用在线标注工具

**Roboflow** (免费):
1. 访问 https://roboflow.com
2. 上传图片
3. 在线标注
4. 导出YOLO格式

**优点**:
- 完全在线，不用安装
- 支持团队协作
- 自动数据增强

**缺点**:
- 需要上传数据
- 免费版有限制

---

**建议: 直接使用方案1（labelme），最省事！** ✅
