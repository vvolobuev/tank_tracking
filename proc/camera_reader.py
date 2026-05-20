import cv2
import logging

logger = logging.getLogger()


class CameraReader:

    def __init__(self, video_path):
        self.video_path = video_path

    def read(self, input_queue):
        cap = cv2.VideoCapture(self.video_path)
        n = 0
        while cap.grab():
            n += 1
        cap.release()
        cap = cv2.VideoCapture(self.video_path)
        for i in range(n):
            ret, frame = cap.read()
            if frame is None or not ret:
                logger.error(f"Кадр {i} не прочитан")
                break
            if i == n - 1:
                phase = "stop"
            else:
                phase = "start"
            input_queue.put((phase, frame))
        cap.release()
