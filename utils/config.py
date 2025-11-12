"""
配置文件 - 所有可调参数集中管理
"""

# ============ 数据采集配置 ============
CAPTURE_CONFIG = {
    # 采样设置
    'frame_interval': 5,              # 每N帧保存一次
    'similarity_threshold': 0.95,      # 画面相似度阈值（0-1，越高越严格去重）

    # 屏幕捕获区域（None表示全屏）
    'capture_region': None,            # 格式: {'top': y, 'left': x, 'width': w, 'height': h}

    # 场景分类
    'brightness_threshold': 100,       # 亮度阈值（0-255），低于此值归为dark文件夹

    # 热键设置
    'hotkeys': {
        'start': 'f9',                 # 开始采集
        'stop': 'f10',                 # 停止采集
        'exit': 'esc'                  # 退出程序
    },

    # 保存设置
    'save_format': 'jpg',              # 图片格式 (jpg/png)
    'jpeg_quality': 95,                # JPEG质量（1-100）
}

# ============ 路径配置 ============
PATHS = {
    'raw_data': 'data/raw_screenshots',
    'bright_dir': 'data/raw_screenshots/bright',
    'dark_dir': 'data/raw_screenshots/dark',
    'metadata': 'data/raw_screenshots/metadata.json',

    'labeled_images': 'data/labeled/images',
    'labeled_labels': 'data/labeled/labels',

    'active_learning': 'data/active_learning',
    'models': 'data/models',
}

# ============ 主动学习配置 ============
ACTIVE_LEARNING_CONFIG = {
    'initial_samples': 100,            # 初次标注数量
    'active_samples': 30,             # 主动学习阶段标注数量

    # 不确定性采样策略
    'uncertainty_methods': {
        'low_confidence': True,        # 低置信度样本
        'high_iou_overlap': True,      # 高重叠度样本
        'edge_cases': True,            # 边界情况（目标在边缘）
    },

    'confidence_threshold': 0.3,       # 低于此值认为是不确定样本
    'iou_threshold': 0.5,              # 高于此值认为是重叠样本
}

# ============ 模型训练配置 ============
TRAIN_CONFIG = {
    # 基础参数
    'model_name': 'yolov8n.pt',        # 预训练模型
    'epochs': 50,                       # 训练轮数
    'batch_size': 16,                   # 批次大小
    'img_size': 640,                    # 图片尺寸

    # 优化器
    'optimizer': 'AdamW',
    'lr0': 0.01,                        # 初始学习率

    # 数据增强
    'augment': True,
    'hsv_h': 0.015,                     # 色调增强
    'hsv_s': 0.7,                       # 饱和度增强
    'hsv_v': 0.4,                       # 明度增强
    'degrees': 0.0,                     # 旋转角度
    'translate': 0.1,                   # 平移
    'scale': 0.5,                       # 缩放
    'fliplr': 0.5,                      # 左右翻转概率

    # 设备
    'device': 'cuda' if True else 'cpu',  # 自动检测会在训练脚本中进行
}

# ============ YOLO数据集配置 ============
DATASET_CONFIG = {
    'names': ['enemy'],                 # 类别名称（CS:GO只检测敌人）
    'nc': 1,                            # 类别数量
}

# ============ 显示配置 ============
DISPLAY_CONFIG = {
    'show_preview': True,               # 是否显示实时预览
    'preview_scale': 0.5,               # 预览缩放比例
    'fps_display': True,                # 显示FPS
}
