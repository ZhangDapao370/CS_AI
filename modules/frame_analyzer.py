"""
帧分析模块 - 去重和场景分类
"""
import cv2
import numpy as np
from typing import Optional


class FrameAnalyzer:
    """帧分析器 - 处理画面去重和场景分类"""

    def __init__(self, similarity_threshold=0.95, brightness_threshold=100):
        """
        初始化帧分析器

        Args:
            similarity_threshold: 画面相似度阈值（0-1），超过此值认为是重复帧
            brightness_threshold: 亮度阈值（0-255），低于此值认为是暗场景
        """
        self.similarity_threshold = similarity_threshold
        self.brightness_threshold = brightness_threshold
        self.last_frame_hash: Optional[np.ndarray] = None

    def calculate_similarity(self, frame1: np.ndarray, frame2: np.ndarray) -> float:
        """
        计算两帧之间的相似度（使用结构相似性）

        Args:
            frame1: 第一帧
            frame2: 第二帧

        Returns:
            float: 相似度（0-1）
        """
        # 转为灰度图（加速计算）
        gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)

        # 调整尺寸到较小分辨率（加速，不影响相似度判断）
        size = (320, 180)
        gray1 = cv2.resize(gray1, size)
        gray2 = cv2.resize(gray2, size)

        # 计算归一化的绝对差异
        diff = cv2.absdiff(gray1, gray2)
        diff_ratio = np.mean(diff) / 255.0

        # 转换为相似度（1 - 差异度）
        similarity = 1.0 - diff_ratio

        return similarity

    def is_similar_to_last(self, current_frame: np.ndarray) -> bool:
        """
        检查当前帧是否与上一帧相似（用于去重）

        Args:
            current_frame: 当前帧

        Returns:
            bool: True表示相似（应该跳过），False表示不相似（应该保存）
        """
        if self.last_frame_hash is None:
            # 第一帧，直接保存
            self.last_frame_hash = self._compute_hash(current_frame)
            return False

        current_hash = self._compute_hash(current_frame)

        # 使用哈希比较（更快）
        similarity = np.mean(self.last_frame_hash == current_hash)

        if similarity < self.similarity_threshold:
            # 画面变化足够大，更新参考帧
            self.last_frame_hash = current_hash
            return False
        else:
            # 画面相似，跳过
            return True

    def _compute_hash(self, frame: np.ndarray) -> np.ndarray:
        """
        计算帧的感知哈希（用于快速相似度比较）

        Args:
            frame: 输入帧

        Returns:
            np.ndarray: 哈希值
        """
        # 转为灰度图
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 缩放到小尺寸
        resized = cv2.resize(gray, (16, 16))

        # 计算DCT
        dct = cv2.dct(np.float32(resized))

        # 取左上角8x8
        dct_low = dct[:8, :8]

        # 计算均值
        avg = np.mean(dct_low)

        # 生成哈希
        hash_value = dct_low > avg

        return hash_value

    def classify_brightness(self, frame: np.ndarray) -> str:
        """
        根据亮度对场景分类

        Args:
            frame: 输入帧

        Returns:
            str: 'bright' 或 'dark'
        """
        # 转为灰度图
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 计算平均亮度
        avg_brightness = np.mean(gray)

        if avg_brightness < self.brightness_threshold:
            return 'dark'
        else:
            return 'bright'

    def get_frame_info(self, frame: np.ndarray) -> dict:
        """
        获取帧的详细信息

        Args:
            frame: 输入帧

        Returns:
            dict: 包含亮度、场景类型等信息
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        return {
            'brightness': float(np.mean(gray)),
            'scene_type': self.classify_brightness(frame),
            'shape': frame.shape,
            'contrast': float(np.std(gray)),  # 标准差代表对比度
        }

    def reset(self):
        """重置分析器状态（用于新的采集会话）"""
        self.last_frame_hash = None
