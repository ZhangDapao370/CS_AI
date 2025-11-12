"""
主动学习脚本
功能：使用训练好的模型筛选"不确定"样本，减少标注工作量
"""
import cv2
import numpy as np
import shutil
from pathlib import Path
from ultralytics import YOLO
import torch

from utils.config import ACTIVE_LEARNING_CONFIG, PATHS


class ActiveLearning:
    """主动学习筛选器"""

    def __init__(self, model_path):
        """
        初始化主动学习筛选器

        Args:
            model_path: 训练好的模型路径
        """
        print(f"加载模型: {model_path}")
        self.model = YOLO(model_path)
        self.config = ACTIVE_LEARNING_CONFIG

    def calculate_uncertainty(self, results):
        """
        计算预测的不确定性

        Args:
            results: YOLO预测结果

        Returns:
            dict: 不确定性指标
        """
        boxes = results.boxes

        if len(boxes) == 0:
            # 没有检测到目标也是一种不确定（可能是漏检）
            return {
                'type': 'no_detection',
                'score': 1.0,
                'reason': '未检测到任何目标（可能是漏检）'
            }

        # 获取置信度
        confidences = boxes.conf.cpu().numpy()

        # 1. 低置信度检测
        min_conf = np.min(confidences)
        if min_conf < self.config['confidence_threshold']:
            return {
                'type': 'low_confidence',
                'score': 1.0 - min_conf,
                'reason': f'存在低置信度检测（{min_conf:.2f}）',
                'confidence': min_conf
            }

        # 2. 多目标重叠（高IoU）
        if len(boxes) > 1:
            xyxy = boxes.xyxy.cpu().numpy()
            max_iou = self._calculate_max_iou(xyxy)

            if max_iou > self.config['iou_threshold']:
                return {
                    'type': 'high_overlap',
                    'score': max_iou,
                    'reason': f'目标高度重叠（IoU={max_iou:.2f}）',
                    'iou': max_iou
                }

        # 3. 边界情况（目标在图像边缘）
        img_h, img_w = results.orig_shape
        edge_score = self._check_edge_cases(boxes.xyxy.cpu().numpy(), img_w, img_h)

        if edge_score > 0.3:
            return {
                'type': 'edge_case',
                'score': edge_score,
                'reason': '目标位于图像边缘'
            }

        # 没有明显的不确定性
        return None

    def _calculate_max_iou(self, boxes):
        """计算多个框之间的最大IoU"""
        max_iou = 0.0

        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                iou = self._calculate_iou(boxes[i], boxes[j])
                max_iou = max(max_iou, iou)

        return max_iou

    def _calculate_iou(self, box1, box2):
        """计算两个框的IoU"""
        x1_min, y1_min, x1_max, y1_max = box1
        x2_min, y2_min, x2_max, y2_max = box2

        # 交集
        inter_xmin = max(x1_min, x2_min)
        inter_ymin = max(y1_min, y2_min)
        inter_xmax = min(x1_max, x2_max)
        inter_ymax = min(y1_max, y2_max)

        inter_area = max(0, inter_xmax - inter_xmin) * max(0, inter_ymax - inter_ymin)

        # 并集
        box1_area = (x1_max - x1_min) * (y1_max - y1_min)
        box2_area = (x2_max - x2_min) * (y2_max - y2_min)
        union_area = box1_area + box2_area - inter_area

        return inter_area / union_area if union_area > 0 else 0

    def _check_edge_cases(self, boxes, img_w, img_h):
        """检查是否有目标在边缘"""
        edge_threshold = 0.05  # 距离边缘5%内算边缘

        max_edge_score = 0.0

        for box in boxes:
            x1, y1, x2, y2 = box

            # 计算距离各边的距离（归一化）
            dist_left = x1 / img_w
            dist_right = (img_w - x2) / img_w
            dist_top = y1 / img_h
            dist_bottom = (img_h - y2) / img_h

            min_dist = min(dist_left, dist_right, dist_top, dist_bottom)

            if min_dist < edge_threshold:
                edge_score = 1.0 - (min_dist / edge_threshold)
                max_edge_score = max(max_edge_score, edge_score)

        return max_edge_score

    def select_uncertain_samples(self, unlabeled_dir, output_dir, num_samples=None):
        """
        从未标注数据中筛选不确定样本

        Args:
            unlabeled_dir: 未标注图片目录
            output_dir: 输出目录
            num_samples: 需要筛选的样本数量（None表示全部）
        """
        if num_samples is None:
            num_samples = self.config['active_samples']

        # 创建输出目录
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # 获取所有未标注图片
        unlabeled_images = []
        for ext in ['*.jpg', '*.png', '*.jpeg']:
            unlabeled_images.extend(Path(unlabeled_dir).glob(ext))

        if len(unlabeled_images) == 0:
            print(f"❌ 未找到未标注图片: {unlabeled_dir}")
            return

        print(f"找到 {len(unlabeled_images)} 张未标注图片")
        print(f"目标筛选数量: {num_samples}")
        print()

        # 预测所有图片并计算不确定性
        print("正在分析图片不确定性...")
        uncertain_samples = []

        for i, img_path in enumerate(unlabeled_images):
            # 预测
            results = self.model(str(img_path), verbose=False)[0]

            # 计算不确定性
            uncertainty = self.calculate_uncertainty(results)

            if uncertainty is not None:
                uncertain_samples.append({
                    'path': img_path,
                    'uncertainty': uncertainty,
                    'score': uncertainty['score']
                })

            # 进度显示
            if (i + 1) % 50 == 0:
                print(f"已分析 {i + 1}/{len(unlabeled_images)} 张...")

        print(f"\n找到 {len(uncertain_samples)} 张不确定样本")

        if len(uncertain_samples) == 0:
            print("⚠ 没有找到不确定样本，模型可能已经很好")
            return

        # 按不确定性得分排序
        uncertain_samples.sort(key=lambda x: x['score'], reverse=True)

        # 选择前N个
        selected = uncertain_samples[:num_samples]

        print(f"\n选择 {len(selected)} 张最不确定的样本")
        print()

        # 复制到输出目录并生成报告
        report_lines = ["主动学习筛选报告", "=" * 60, ""]

        for i, sample in enumerate(selected):
            # 复制图片
            dest_path = output_path / sample['path'].name
            shutil.copy(sample['path'], dest_path)

            # 记录信息
            uncertainty = sample['uncertainty']
            report_lines.append(
                f"{i + 1}. {sample['path'].name}\n"
                f"   类型: {uncertainty['type']}\n"
                f"   得分: {uncertainty['score']:.3f}\n"
                f"   原因: {uncertainty['reason']}\n"
            )

            # 可视化预测结果
            if i < 10:  # 只可视化前10张
                self._visualize_prediction(sample['path'], output_path, uncertainty)

        # 保存报告
        report_path = output_path / "selection_report.txt"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))

        print("=" * 60)
        print("筛选完成")
        print("=" * 60)
        print(f"输出目录: {output_path.absolute()}")
        print(f"选中图片: {len(selected)} 张")
        print(f"筛选报告: {report_path}")
        print()

        # 统计不确定性类型
        type_counts = {}
        for sample in selected:
            uc_type = sample['uncertainty']['type']
            type_counts[uc_type] = type_counts.get(uc_type, 0) + 1

        print("不确定性类型分布:")
        for uc_type, count in type_counts.items():
            print(f"  {uc_type}: {count} 张")

        print("\n" + "=" * 60)
        print("下一步：使用labelImg标注这些难样本")
        print(f"标注目录: {output_path.absolute()}")
        print("完成后重新训练模型以提升性能")
        print("=" * 60)

    def _visualize_prediction(self, img_path, output_dir, uncertainty):
        """可视化预测结果（调试用）"""
        # 读取图片
        img = cv2.imread(str(img_path))

        # 预测
        results = self.model(img, verbose=False)[0]

        # 绘制检测框
        annotated = results.plot()

        # 添加不确定性信息
        text = f"{uncertainty['type']}: {uncertainty['score']:.2f}"
        cv2.putText(annotated, text, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # 保存
        vis_path = output_dir / f"vis_{img_path.name}"
        cv2.imwrite(str(vis_path), annotated)


def main():
    """主函数"""
    print("=" * 60)
    print("主动学习样本筛选")
    print("=" * 60)
    print()

    # 检查是否有训练好的模型
    models_dir = Path(PATHS['models'])
    if not models_dir.exists():
        print("❌ 错误：未找到训练好的模型")
        print("   请先运行 'python train_model.py' 训练模型")
        return

    # 查找最新的模型
    model_dirs = sorted(models_dir.glob("train_*"), key=lambda x: x.stat().st_mtime, reverse=True)

    if not model_dirs:
        print("❌ 错误：未找到训练好的模型")
        print("   请先运行 'python train_model.py' 训练模型")
        return

    # 使用最新模型的best权重
    latest_model_dir = model_dirs[0]
    best_model = latest_model_dir / 'weights' / 'best.pt'

    if not best_model.exists():
        print(f"❌ 错误：未找到模型权重 {best_model}")
        return

    print(f"使用模型: {best_model}")
    print()

    # 初始化主动学习
    al = ActiveLearning(str(best_model))

    # 从原始截图中筛选（排除已标注的）
    labeled_images = set([p.stem for p in Path(PATHS['labeled_images']).glob("*")])

    # 合并bright和dark目录
    unlabeled_bright = [p for p in Path(PATHS['bright_dir']).glob("*")
                        if p.stem not in labeled_images]
    unlabeled_dark = [p for p in Path(PATHS['dark_dir']).glob("*")
                      if p.stem not in labeled_images]

    all_unlabeled = unlabeled_bright + unlabeled_dark

    print(f"未标注图片数量: {len(all_unlabeled)}")

    if len(all_unlabeled) == 0:
        print("⚠ 没有未标注图片可供筛选")
        print("  请先运行数据采集获取更多数据")
        return

    # 临时保存未标注图片到一个目录
    temp_unlabeled_dir = Path("data/temp_unlabeled")
    temp_unlabeled_dir.mkdir(exist_ok=True, parents=True)

    for img in all_unlabeled:
        shutil.copy(img, temp_unlabeled_dir / img.name)

    # 筛选不确定样本
    output_dir = Path(PATHS['active_learning'])
    al.select_uncertain_samples(
        str(temp_unlabeled_dir),
        str(output_dir),
        num_samples=ACTIVE_LEARNING_CONFIG['active_samples']
    )

    # 清理临时目录
    shutil.rmtree(temp_unlabeled_dir)


if __name__ == "__main__":
    main()
