import logging
import os
import queue
import sys

import cv2

logger = logging.getLogger()


class VideoWriter:

    def __init__(self, fps, out_path, total_frames):
        self.fps = fps
        self.out_path = out_path
        self.total_frames = max(1, int(total_frames))
        self.written = 0
        self.writer = None

    @staticmethod
    def draw_bbox(frame, bboxes, color):
        for bbox in bboxes:
            x, y, w, h = map(int, bbox)
            x1 = x
            y1 = y
            x2 = x + w
            y2 = y + h
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 1)
            size = 20
            corners = [
                ((x1, y1), (x1 + size, y1), (x1, y1 + size)),
                ((x2, y1), (x2 - size, y1), (x2, y1 + size)),
                ((x1, y2), (x1 + size, y2), (x1, y2 - size)),
                ((x2, y2), (x2 - size, y2), (x2, y2 - size)),
            ]
            for (start, end1, end2) in corners:
                cv2.line(frame, start, end1, color, 2)
                cv2.line(frame, start, end2, color, 2)

    def progress_line(self, final=False):
        cur = min(self.written, self.total_frames)
        pct = 100.0 * cur / self.total_frames
        bar_w = 40
        filled = int(bar_w * cur / self.total_frames)
        filled = min(bar_w, max(0, filled))
        bar = "#" * filled + "-" * (bar_w - filled)
        sys.stdout.write(f"\r{bar} {pct:.1f}%  ({cur}/{self.total_frames})")
        sys.stdout.flush()
        if final:
            sys.stdout.write("\n")
            sys.stdout.flush()

    def process(self, results_queue):
        while True:
            try:
                value = results_queue.get(timeout=1)
                bboxes, frame, phase = value
                if self.writer is None:
                    h, w = frame.shape[:2]
                    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
                    self.writer = cv2.VideoWriter(
                        self.out_path, fourcc, self.fps, (w, h)
                    )
                self.draw_bbox(frame, bboxes, (255, 0, 0))
                self.writer.write(frame)
                self.written += 1
                self.progress_line()
                if phase == "stop":
                    self.writer.release()
                    self.writer = None
                    self.progress_line(final=True)
                    break
            except queue.Empty:
                continue
            except Exception as ex:
                logging.error(f"Ошибка при записи видео: {ex}")
