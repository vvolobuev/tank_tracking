import logging
import os
import sys
from multiprocessing import Process, Queue
from threading import Thread

import cv2
from dotenv import load_dotenv
from proc import camera_reader
from proc import video_writer
from track import object_tracker


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s - %(filename)s - %(lineno)d",
)
logger = logging.getLogger()


def start_process(target, args):
    process = Process(target=target, args=args)
    process.daemon = False
    process.start()
    return process


def start_thread(target, args):
    thread = Thread(target=target, args=args)
    thread.daemon = True
    thread.start()
    return thread


def frame_count(video_path):
    cap = cv2.VideoCapture(video_path)
    n = 0
    while cap.grab():
        n += 1
    cap.release()
    return max(n, 1)


def save_first_frame(video_path):
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    cap.release()
    if frame is None or not ret:
        raise RuntimeError(f"Не удалось прочитать первый кадр: {video_path}")
    box = object_tracker.Tracker.bbox_from_rect(frame)
    vis = frame.copy()
    video_writer.VideoWriter.draw_bbox(vis, [list(box)], (255, 0, 0))
    os.makedirs("frames", exist_ok=True)
    path = os.path.join("frames", "first_frame.png")
    cv2.imwrite(path, vis)


if __name__ == "__main__":
    load_dotenv()
    video_path = os.getenv("VIDEO_PATH") or "MOV_20260518_174347_752.mp4"
    out_path = os.getenv("OUTPUT_PATH", "out_tracked.mp4")
    save_first_frame(video_path)
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()

    n_frames = frame_count(video_path)

    tracker_queue = Queue(100)
    results_queue = Queue(100)

    camera_reader = camera_reader.CameraReader(video_path)
    object_tracker = object_tracker.Tracker()
    video_writer = video_writer.VideoWriter(fps, out_path, n_frames)

    process_args = [
        (object_tracker.queue_track, (tracker_queue, results_queue)),
    ]

    thread_args = [
        (camera_reader.read, (tracker_queue,)),
        (video_writer.process, (results_queue,)),
    ]

    processes = []
    for target, args in process_args:
        p = start_process(target, args)
        processes.append(p)

    threads = []
    for target, args in thread_args:
        t = start_thread(target, args)
        threads.append(t)

    try:
        for p in processes:
            p.join()
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        logger.warning("Все процессы завершены")
        sys.exit()
