"""
屏幕捕获模块 - 高性能截图
"""
import numpy as np
from mss import mss
import time


class ScreenCapture:
    """高性能屏幕捕获类"""

    def __init__(self, region=None):
        """
        初始化屏幕捕获器

        Args:
            region: 捕获区域字典 {'top': y, 'left': x, 'width': w, 'height': h}
                   None表示捕获主显示器全屏
        """
        self.sct = mss()
        self.region = region
        self.monitor = self._get_monitor()

        # 性能统计
        self.frame_count = 0
        self.start_time = time.time()

    def _get_monitor(self):
        """获取捕获区域配置"""
        if self.region is None:
            # 使用主显示器（索引1）
            return self.sct.monitors[1]
        else:
            return self.region

    def capture_frame(self):
        """
        捕获一帧画面

        Returns:
            numpy.ndarray: BGR格式的图像数组 (H, W, 3)
        """
        # 使用mss截图（比PIL快3-5倍）
        screenshot = self.sct.grab(self.monitor)

        # 转换为numpy数组
        frame = np.array(screenshot)

        # 转换BGRA -> BGR（去除alpha通道）
        frame = frame[:, :, :3]

        # mss返回的是BGRA格式，需要转为BGR（OpenCV格式）
        frame = frame[:, :, [2, 1, 0]]

        self.frame_count += 1
        return frame

    def get_fps(self):
        """
        获取当前捕获帧率

        Returns:
            float: 帧率
        """
        elapsed = time.time() - self.start_time
        if elapsed > 0:
            return self.frame_count / elapsed
        return 0.0

    def reset_stats(self):
        """重置性能统计"""
        self.frame_count = 0
        self.start_time = time.time()

    def get_monitor_info(self):
        """
        获取捕获区域信息

        Returns:
            dict: 区域信息
        """
        return {
            'width': self.monitor['width'],
            'height': self.monitor['height'],
            'top': self.monitor.get('top', 0),
            'left': self.monitor.get('left', 0),
        }

    def __del__(self):
        """清理资源"""
        if hasattr(self, 'sct'):
            self.sct.close()
