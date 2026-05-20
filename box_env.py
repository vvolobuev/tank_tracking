import json
import os
import cv2

ctx = {"img": None, "drag": False, "x0": 0, "y0": 0, "x1": 0, "y1": 0}


def redraw():
    vis = ctx["img"].copy()
    a, b, c, d = ctx["x0"], ctx["y0"], ctx["x1"], ctx["y1"]
    if (a, b) != (c, d):
        cv2.rectangle(vis, (a, b), (c, d), (0, 255, 0), 2)
    cv2.imshow("frame", vis)


def on_mouse(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        ctx["drag"] = True
        ctx["x0"] = ctx["x1"] = x
        ctx["y0"] = ctx["y1"] = y
        redraw()
    elif event == cv2.EVENT_MOUSEMOVE and ctx["drag"]:
        ctx["x1"], ctx["y1"] = x, y
        redraw()
    elif event == cv2.EVENT_LBUTTONUP:
        ctx["drag"] = False
        ctx["x1"], ctx["y1"] = x, y
        redraw()


def save_env():
    h, w = ctx["img"].shape[:2]
    x1, x2 = sorted((ctx["x0"], ctx["x1"]))
    y1, y2 = sorted((ctx["y0"], ctx["y1"]))
    arr = [round(x1 / w, 5), round(y1 / h, 5), round(x2 / w, 5), round(y2 / h, 5)]
    with open(".env", "w", encoding="utf-8") as f:
        f.write(f"RECT={json.dumps(arr)}\n")


def main():
    path = os.path.join("frames", "frame_0001.png")
    ctx["img"] = cv2.imread(path)
    if ctx["img"] is None:
        raise SystemExit(path)
    cv2.namedWindow("frame")
    cv2.setMouseCallback("frame", on_mouse)
    redraw()
    while True:
        k = cv2.waitKey(30) & 0xFF
        if k in (13, 10):
            save_env()
            break
        if k == 27:
            break
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
