"""
实时检测演示脚本
功能：实时捕获游戏画面并检测敌人
"""
import cv2
import time
import keyboard
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import torch

from modules.screen_capture import ScreenCapture


class RealtimeDetector:
    """实时检测器"""

    def __init__(self, model_path=None):
        """初始化检测器"""
        # 加载模型
        if model_path is None:
            model_path = self._find_latest_model()

        if model_path is None:
            print("❌ 错误：未找到训练好的模型")
            print("   请先运行 'python train_model.py' 训练模型")
            exit(1)

        print(f"加载模型: {model_path}")
        self.model = YOLO(model_path)

        # 检查GPU
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"使用设备: {self.device.upper()}")

        # 初始化屏幕捕获
        self.screen_capture = ScreenCapture()

        # 统计信息
        self.fps = 0.0
        self.frame_count = 0
        self.total_detections = 0
        self.is_running = False
        self.is_detecting = False

        # 显示配置
        self.show_fps = True
        self.show_confidence = True
        self.confidence_threshold = 0.25  # 最低显示置信度

        print("\n" + "=" * 60)
        print("实时检测演示已启动")
        print("=" * 60)
        print("热键说明:")
        print("  F9  - 开始/暂停检测")
        print("  F8  - 退出程序")
        print("  C   - 切换置信度显示")
        print("  F   - 切换FPS显示")
        print("=" * 60)
        print("\n等待开始检测...\n")

    def _find_latest_model(self):
        """查找最新训练的模型"""
        models_dir = Path("data/models")
        if not models_dir.exists():
            return None

        model_dirs = sorted(models_dir.glob("train_*"),
                          key=lambda x: x.stat().st_mtime,
                          reverse=True)

        if not model_dirs:
            return None

        best_model = model_dirs[0] / 'weights' / 'best.pt'
        if best_model.exists():
            return str(best_model)

        return None

    def _register_hotkeys(self):
        """注册热键"""
        keyboard.add_hotkey('f9', self._toggle_detection)
        keyboard.add_hotkey('f8', self._exit)
        keyboard.add_hotkey('c', self._toggle_confidence)
        keyboard.add_hotkey('f', self._toggle_fps)

    def _toggle_detection(self):
        """切换检测状态"""
        self.is_detecting = not self.is_detecting
        status = "开始" if self.is_detecting else "暂停"
        print(f"\n[{self._get_time()}] {status}检测")

    def _exit(self):
        """退出程序"""
        print(f"\n[{self._get_time()}] 正在退出...")
        self.is_running = False

    def _toggle_confidence(self):
        """切换置信度显示"""
        self.show_confidence = not self.show_confidence
        status = "显示" if self.show_confidence else "隐藏"
        print(f"\n[{self._get_time()}] {status}置信度")

    def _toggle_fps(self):
        """切换FPS显示"""
        self.show_fps = not self.show_fps
        status = "显示" if self.show_fps else "隐藏"
        print(f"\n[{self._get_time()}] {status}FPS")

    def _get_time(self):
        """获取当前时间字符串"""
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")

    def _draw_detections(self, frame, results):
        """
        在帧上绘制检测结果

        Args:
            frame: 原始帧
            results: YOLO检测结果
        """
        # 确保frame是连续数组（修复OpenCV兼容性问题）
        if not frame.flags['C_CONTIGUOUS']:
            frame = np.ascontiguousarray(frame)

        boxes = results.boxes

        if len(boxes) == 0:
            return frame

        # 定义类别颜色（BGR格式）
        class_colors = {
            0: (0, 0, 255),      # enemy - 红色
            1: (0, 255, 0),      # teammate - 绿色
        }

        class_names = ['enemy', 'teammate']

        # 绘制每个检测框
        for box in boxes:
            # 获取坐标
            x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().numpy())

            # 获取置信度和类别
            confidence = float(box.conf[0])
            class_id = int(box.cls[0])

            # 过滤低置信度
            if confidence < self.confidence_threshold:
                continue

            # 获取类别信息
            class_name = class_names[class_id] if class_id < len(class_names) else f"class_{class_id}"
            color = class_colors.get(class_id, (255, 255, 255))  # 默认白色

            # 绘制边界框
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)

            # 绘制标签
            if self.show_confidence:
                label = f"{class_name} {confidence:.2f}"
            else:
                label = class_name

            # 标签背景
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(frame,
                        (x1, y1 - label_size[1] - 10),
                        (x1 + label_size[0] + 10, y1),
                        color, -1)

            # 标签文字
            cv2.putText(frame, label,
                       (x1 + 5, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                       (255, 255, 255), 2)

        return frame

    def _draw_status(self, frame):
        """绘制状态信息"""
        h, w = frame.shape[:2]

        # 状态栏背景
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 120), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)

        # 检测状态
        status = "DETECTING" if self.is_detecting else "PAUSED"
        color = (0, 255, 0) if self.is_detecting else (0, 165, 255)
        cv2.putText(frame, f"Status: {status}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        # FPS
        if self.show_fps:
            cv2.putText(frame, f"FPS: {self.fps:.1f}", (10, 65),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # 检测统计
        cv2.putText(frame, f"Total Detections: {self.total_detections}", (10, 100),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # 右上角显示热键提示
        tips = [
            "F9: Start/Pause",
            "F8: Exit",
            "C: Confidence",
            "F: FPS"
        ]

        for i, tip in enumerate(tips):
            cv2.putText(frame, tip, (w - 250, 30 + i * 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

        return frame

    def run(self):
        """主循环"""
        self.is_running = True
        self._register_hotkeys()

        # FPS计算
        fps_start_time = time.time()
        fps_frame_count = 0

        try:
            while self.is_running:
                # 捕获帧
                frame = self.screen_capture.capture_frame()
                self.frame_count += 1

                # 如果正在检测
                if self.is_detecting:
                    # 推理
                    results = self.model(frame, verbose=False, device=self.device)[0]

                    # 统计检测数量
                    num_detections = len(results.boxes)
                    self.total_detections += num_detections

                    # 绘制检测框
                    frame = self._draw_detections(frame, results)

                    # 如果检测到敌人，打印信息
                    if num_detections > 0:
                        print(f"[{self._get_time()}] 检测到 {num_detections} 个敌人", end='\r')

                # 绘制状态信息
                frame = self._draw_status(frame)

                # 计算FPS
                fps_frame_count += 1
                if fps_frame_count >= 10:
                    elapsed = time.time() - fps_start_time
                    self.fps = fps_frame_count / elapsed
                    fps_start_time = time.time()
                    fps_frame_count = 0

                # 缩放显示（如果分辨率太高）
                h, w = frame.shape[:2]
                display_frame = frame
                if w > 1920:
                    scale = 1920 / w
                    display_frame = cv2.resize(frame, None, fx=scale, fy=scale)

                # 显示
                cv2.imshow('Realtime Enemy Detection', display_frame)

                # 检查退出
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

                # 控制帧率（避免CPU占用过高）
                time.sleep(0.001)

        except KeyboardInterrupt:
            print("\n检测到Ctrl+C，正在退出...")

        finally:
            self._cleanup()

    def _cleanup(self):
        """清理资源"""
        print("\n" + "=" * 60)
        print("检测会话总结")
        print("=" * 60)
        print(f"总帧数: {self.frame_count}")
        print(f"检测到的敌人总数: {self.total_detections}")
        print(f"平均FPS: {self.fps:.1f}")
        print("=" * 60)
        print("实时检测已关闭")
        print("=" * 60)

        cv2.destroyAllWindows()


def main():
    """主函数"""
    import sys

    # 可选：从命令行指定模型路径
    model_path = None
    if len(sys.argv) > 1:
        model_path = sys.argv[1]

    # 启动检测器
    detector = RealtimeDetector(model_path)
    detector.run()


if __name__ == "__main__":
    main()
