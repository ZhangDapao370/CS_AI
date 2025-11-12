"""
数据采集主程序
功能：
- 智能截图（去重、降采样）
- 场景分类
- 热键控制
- 实时状态显示
"""
import cv2
import os
import json
import time
from datetime import datetime
from pathlib import Path
import keyboard
import numpy as np

from modules.screen_capture import ScreenCapture
from modules.frame_analyzer import FrameAnalyzer
from utils.config import CAPTURE_CONFIG, PATHS, DISPLAY_CONFIG


class DataCollector:
    """数据采集器"""

    def __init__(self):
        """初始化采集器"""
        # 初始化组件
        self.screen_capture = ScreenCapture(region=CAPTURE_CONFIG['capture_region'])
        self.frame_analyzer = FrameAnalyzer(
            similarity_threshold=CAPTURE_CONFIG['similarity_threshold'],
            brightness_threshold=CAPTURE_CONFIG['brightness_threshold']
        )

        # 状态控制
        self.is_collecting = False
        self.is_running = True
        self.frame_count = 0
        self.saved_count = 0
        self.skipped_count = 0

        # 元数据
        self.metadata = {
            'session_start': None,
            'session_end': None,
            'frames_captured': 0,
            'frames_saved': 0,
            'frames_skipped': 0,
            'images': []
        }

        # 创建保存目录
        self._ensure_directories()

        # 注册热键
        self._register_hotkeys()

        print("=" * 60)
        print("数据采集器已启动")
        print("=" * 60)
        print(f"屏幕分辨率: {self.screen_capture.get_monitor_info()['width']}x{self.screen_capture.get_monitor_info()['height']}")
        print(f"采样间隔: 每 {CAPTURE_CONFIG['frame_interval']} 帧")
        print(f"相似度阈值: {CAPTURE_CONFIG['similarity_threshold']}")
        print(f"保存格式: {CAPTURE_CONFIG['save_format'].upper()}")
        print("=" * 60)
        print("热键说明:")
        print(f"  {CAPTURE_CONFIG['hotkeys']['start'].upper()} - 开始/继续采集")
        print(f"  {CAPTURE_CONFIG['hotkeys']['stop'].upper()} - 暂停采集")
        print(f"  {CAPTURE_CONFIG['hotkeys']['exit'].upper()} - 退出程序")
        print("=" * 60)
        print("\n等待开始采集...\n")

    def _ensure_directories(self):
        """确保所有必要的目录存在"""
        for path in [PATHS['bright_dir'], PATHS['dark_dir']]:
            Path(path).mkdir(parents=True, exist_ok=True)

    def _register_hotkeys(self):
        """注册热键"""
        keyboard.add_hotkey(CAPTURE_CONFIG['hotkeys']['start'], self._start_collection)
        keyboard.add_hotkey(CAPTURE_CONFIG['hotkeys']['stop'], self._stop_collection)
        keyboard.add_hotkey(CAPTURE_CONFIG['hotkeys']['exit'], self._exit_program)

    def _start_collection(self):
        """开始采集"""
        if not self.is_collecting:
            self.is_collecting = True
            if self.metadata['session_start'] is None:
                self.metadata['session_start'] = datetime.now().isoformat()
            print(f"\n[{self._get_timestamp()}] ✓ 开始采集...")

    def _stop_collection(self):
        """停止采集"""
        if self.is_collecting:
            self.is_collecting = False
            print(f"\n[{self._get_timestamp()}] ⏸ 暂停采集")
            print(f"当前已保存: {self.saved_count} 张")

    def _exit_program(self):
        """退出程序"""
        print(f"\n[{self._get_timestamp()}] 正在退出...")
        self.is_running = False

    def _get_timestamp(self):
        """获取时间戳字符串"""
        return datetime.now().strftime("%H:%M:%S")

    def _save_frame(self, frame: np.ndarray, scene_type: str):
        """
        保存帧到文件

        Args:
            frame: 图像帧
            scene_type: 场景类型 ('bright' 或 'dark')
        """
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        filename = f"frame_{timestamp}.{CAPTURE_CONFIG['save_format']}"

        # 确定保存路径
        if scene_type == 'bright':
            save_dir = PATHS['bright_dir']
        else:
            save_dir = PATHS['dark_dir']

        filepath = os.path.join(save_dir, filename)

        # 保存图像
        if CAPTURE_CONFIG['save_format'] == 'jpg':
            cv2.imwrite(filepath, frame, [cv2.IMWRITE_JPEG_QUALITY, CAPTURE_CONFIG['jpeg_quality']])
        else:
            cv2.imwrite(filepath, frame)

        # 记录元数据
        frame_info = self.frame_analyzer.get_frame_info(frame)
        self.metadata['images'].append({
            'filename': filename,
            'path': filepath,
            'scene_type': scene_type,
            'timestamp': datetime.now().isoformat(),
            'brightness': frame_info['brightness'],
            'contrast': frame_info['contrast'],
            'resolution': f"{frame.shape[1]}x{frame.shape[0]}"
        })

        self.saved_count += 1

    def _save_metadata(self):
        """保存元数据到JSON文件"""
        self.metadata['session_end'] = datetime.now().isoformat()
        self.metadata['frames_captured'] = self.frame_count
        self.metadata['frames_saved'] = self.saved_count
        self.metadata['frames_skipped'] = self.skipped_count

        with open(PATHS['metadata'], 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=2, ensure_ascii=False)

    def _display_status(self, frame: np.ndarray, fps: float):
        """
        在帧上显示状态信息

        Args:
            frame: 当前帧
            fps: 当前帧率
        """
        if not DISPLAY_CONFIG['show_preview']:
            return

        # 创建副本避免修改原图
        display_frame = frame.copy()

        # 缩放预览
        scale = DISPLAY_CONFIG['preview_scale']
        display_frame = cv2.resize(display_frame, None, fx=scale, fy=scale)

        # 绘制状态信息
        status = "COLLECTING" if self.is_collecting else "PAUSED"
        color = (0, 255, 0) if self.is_collecting else (0, 165, 255)

        # 状态栏背景
        cv2.rectangle(display_frame, (0, 0), (display_frame.shape[1], 100), (0, 0, 0), -1)

        # 文本信息
        cv2.putText(display_frame, f"Status: {status}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.putText(display_frame, f"Saved: {self.saved_count} | Skipped: {self.skipped_count}", (10, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

        if DISPLAY_CONFIG['fps_display']:
            cv2.putText(display_frame, f"FPS: {fps:.1f}", (10, 85),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)

        # 显示
        cv2.imshow('Data Collector', display_frame)
        cv2.waitKey(1)

    def run(self):
        """主循环"""
        try:
            while self.is_running:
                # 捕获帧
                frame = self.screen_capture.capture_frame()
                self.frame_count += 1

                # 计算FPS
                fps = self.screen_capture.get_fps()

                # 显示状态
                self._display_status(frame, fps)

                # 如果正在采集
                if self.is_collecting:
                    # 检查是否到达采样间隔
                    if self.frame_count % CAPTURE_CONFIG['frame_interval'] == 0:
                        # 检查是否与上一帧相似
                        if not self.frame_analyzer.is_similar_to_last(frame):
                            # 分类场景
                            scene_type = self.frame_analyzer.classify_brightness(frame)

                            # 保存帧
                            self._save_frame(frame, scene_type)

                            # 打印进度
                            if self.saved_count % 10 == 0:
                                print(f"[{self._get_timestamp()}] 已保存 {self.saved_count} 张 "
                                      f"(跳过 {self.skipped_count} 张相似帧) | FPS: {fps:.1f}")
                        else:
                            self.skipped_count += 1

                # 控制循环速率（避免CPU占用过高）
                time.sleep(0.001)

        except KeyboardInterrupt:
            print("\n检测到Ctrl+C，正在退出...")

        finally:
            self._cleanup()

    def _cleanup(self):
        """清理资源"""
        print("\n" + "=" * 60)
        print("采集会话总结")
        print("=" * 60)
        print(f"总帧数: {self.frame_count}")
        print(f"已保存: {self.saved_count}")
        print(f"跳过（相似帧）: {self.skipped_count}")

        if self.saved_count > 0:
            # 统计场景分布
            bright_count = len([img for img in self.metadata['images'] if img['scene_type'] == 'bright'])
            dark_count = len([img for img in self.metadata['images'] if img['scene_type'] == 'dark'])

            print(f"\n场景分布:")
            print(f"  明亮场景: {bright_count} 张")
            print(f"  黑暗场景: {dark_count} 张")

            # 保存元数据
            self._save_metadata()
            print(f"\n元数据已保存至: {PATHS['metadata']}")

        print("=" * 60)
        print("数据采集器已关闭")
        print("=" * 60)

        # 关闭窗口
        cv2.destroyAllWindows()


def main():
    """主函数"""
    collector = DataCollector()
    collector.run()


if __name__ == "__main__":
    main()
