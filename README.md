ОТСЛЕЖИВАНИЕ ТАНКА НА ВИДЕО С ДРОНА

CSRT-трекер, bbox из .env, запись ролика с рамкой

Файлы:

1) main.py - запуск пайплайна (чтение видео, трекер в отдельном процессе, запись результата в потоке)
2) box_env.py - разметка начального bbox на кадре, сохранение RECT в .env
3) proc/camera_reader.py - чтение всех кадров и передача в очередь
4) track/object_tracker.py - трекинг CSRT по RECT
5) proc/video_writer.py - отрисовка bbox и запись выходного видео
6) .env - RECT, VIDEO_PATH, OUTPUT_PATH
7) requirements.txt - зависимости Python
8) frames/first_frame.png - первый кадр с bbox (создаётся в main.py)
9) MOV_20260518_174347_752.mp4 - исходное видео
10) out_tracked.mp4 - результат с трекингом

Запуск:

1) python3 -m venv .venv
2) source .venv/bin/activate
3) pip install -r requirements.txt
4) python main.py

Разметка танка на первом кадре (если нужно обновить RECT):

python box_env.py

В .env также можно задать VIDEO_PATH и OUTPUT_PATH.

Первый кадр с начальным bbox:

![first_frame](frames/first_frame.png)
