import json
import logging
import os
import queue

import cv2
from dotenv import load_dotenv

logger = logging.getLogger()


class Tracker:

    def __init__(self):
        self.tracker = None
        self.tracking = False

    @staticmethod
    def bbox_from_rect(frame):
        rx1, ry1, rx2, ry2 = json.loads(os.environ["RECT"])
        h, w = frame.shape[:2]
        x1 = int(rx1 * w)
        y1 = int(ry1 * h)
        x2 = int(rx2 * w)
        y2 = int(ry2 * h)
        bw = max(1, x2 - x1)
        bh = max(1, y2 - y1)
        return x1, y1, bw, bh

    def queue_track(self, tracker_queue, results_queue):
        load_dotenv()
        while True:
            try:
                phase, frame = tracker_queue.get(timeout=1)
                if phase == "start":
                    if not self.tracking:
                        box = self.bbox_from_rect(frame)
                        self.tracker = cv2.TrackerCSRT_create()
                        self.tracker.init(frame, box)
                        self.tracking = True
                        bboxes = [list(box)]
                    else:
                        ok, box = self.tracker.update(frame)
                        bboxes = [[int(v) for v in box]] if ok else []
                    results_queue.put((bboxes, frame, phase))
                elif phase == "stop":
                    bboxes = []
                    if self.tracking and self.tracker is not None:
                        ok, box = self.tracker.update(frame)
                        if ok:
                            bboxes = [[int(v) for v in box]]
                    results_queue.put((bboxes, frame, phase))
                    break
            except queue.Empty:
                continue
            except Exception as ex:
                logger.error(f"Ошибка в object tracker: {str(ex)}", exc_info=True)
