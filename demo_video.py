"""
视频检测演示
功能：对录制的游戏视频进行敌人检测
"""
import cv2
import sys
from pathlib import Path
from ultralytics import YOLO
import time


def find_latest_model():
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
    return str(best_model) if best_model.exists() else None


def detect_video(video_path, model_path=None, save_result=True, show_preview=True):
    """
    检测视频文件

    Args:
        video_path: 视频路径
        model_path: 模型路径（None则自动查找）
        save_result: 是否保存标注后的视频
        show_preview: 是否显示预览
    """
    # 加载模型
    if model_path is None:
        model_path = find_latest_model()

    if model_path is None:
        print("❌ 错误：未找到训练好的模型")
        print("   请先运行 'python train_model.py' 训练模型")
        return

    print("=" * 60)
    print("视频检测")
    print("=" * 60)
    print(f"模型: {model_path}")
    print(f"视频: {video_path}")
    print()

    # 加载模型
    model = YOLO(model_path)

    # 打开视频
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"❌ 错误：无法打开视频文件")
        return

    # 获取视频信息
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"视频信息:")
    print(f"  分辨率: {width}x{height}")
    print(f"  帧率: {fps} FPS")
    print(f"  总帧数: {total_frames}")
    print(f"  时长: {total_frames/fps:.1f} 秒")
    print()

    # 准备输出视频
    out = None
    if save_result:
        output_dir = Path("demo_results")
        output_dir.mkdir(exist_ok=True)

        video_name = Path(video_path).stem
        output_path = output_dir / f"detected_{video_name}.mp4"

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))

        print(f"输出视频: {output_path}")
        print()

    # 统计信息
    total_enemy = 0
    total_teammate = 0
    frames_with_detections = 0
    frame_idx = 0
    start_time = time.time()

    print("开始检测...")
    print("按 'Q' 键提前退出\n")

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            frame_idx += 1

            # 检测
            results = model(frame, verbose=False)[0]

            # 统计各类别
            enemy_count = 0
            teammate_count = 0
            for box in results.boxes:
                class_id = int(box.cls[0])
                if class_id == 0:
                    enemy_count += 1
                    total_enemy += 1
                elif class_id == 1:
                    teammate_count += 1
                    total_teammate += 1

            if enemy_count > 0 or teammate_count > 0:
                frames_with_detections += 1

            # 绘制结果
            annotated = results.plot()

            # 添加信息
            info_text = f"Frame: {frame_idx}/{total_frames} | Enemy: {enemy_count} | Teammate: {teammate_count}"
            cv2.putText(annotated, info_text, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            # 保存
            if out is not None:
                out.write(annotated)

            # 显示
            if show_preview:
                # 缩放显示（如果分辨率太高）
                if width > 1280:
                    scale = 1280 / width
                    display_frame = cv2.resize(annotated, None, fx=scale, fy=scale)
                else:
                    display_frame = annotated

                cv2.imshow('Video Detection', display_frame)

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\n用户中断...")
                    break

            # 进度显示
            if frame_idx % 30 == 0:
                progress = (frame_idx / total_frames) * 100
                elapsed = time.time() - start_time
                fps_actual = frame_idx / elapsed if elapsed > 0 else 0
                print(f"进度: {progress:.1f}% ({frame_idx}/{total_frames}) | "
                      f"检测FPS: {fps_actual:.1f} | "
                      f"Enemy: {enemy_count} | Teammate: {teammate_count}", end='\r')

    except KeyboardInterrupt:
        print("\n检测到Ctrl+C，正在退出...")

    finally:
        # 清理
        cap.release()
        if out is not None:
            out.release()
        cv2.destroyAllWindows()

        # 总结
        elapsed = time.time() - start_time

        print("\n\n" + "=" * 60)
        print("检测完成")
        print("=" * 60)
        print(f"处理帧数: {frame_idx}/{total_frames}")
        print(f"检测到的敌人总数: {total_enemy}")
        print(f"检测到的队友总数: {total_teammate}")
        print(f"包含检测的帧数: {frames_with_detections}")
        if frames_with_detections > 0:
            print(f"平均每帧敌人数: {total_enemy/frames_with_detections:.1f}")
            print(f"平均每帧队友数: {total_teammate/frames_with_detections:.1f}")
        print(f"处理时间: {elapsed:.1f} 秒")
        print(f"处理速度: {frame_idx/elapsed:.1f} FPS")

        if save_result and out is not None:
            print(f"\n✓ 标注视频已保存: {output_path}")

        print("=" * 60)


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python demo_video.py <video_path> [model_path]")
        print()
        print("示例:")
        print("  python demo_video.py gameplay.mp4")
        print("  python demo_video.py recording.avi data/models/train_xxx/weights/best.pt")
        print()
        print("支持的视频格式: .mp4, .avi, .mov, .mkv 等")
        return

    video_path = sys.argv[1]

    if not Path(video_path).exists():
        print(f"❌ 错误：视频文件不存在 {video_path}")
        return

    # 可选的模型路径
    model_path = sys.argv[2] if len(sys.argv) > 2 else None

    # 检测
    detect_video(video_path, model_path)


if __name__ == "__main__":
    main()
