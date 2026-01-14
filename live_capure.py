import cv2
import numpy as np

IPHONE_WIDTH_MM = 71.6
IPHONE_HEIGHT_MM = 147.6

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise RuntimeError("Webcam konnte nicht geöffnet werden")

ref_rect = None
obj_rect = None
drawing = False
start_point = None
mode = "ref"  # "ref" oder "obj"

def mouse_callback(event, x, y, flags, param):
    global drawing, start_point, ref_rect, obj_rect, mode

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_point = (x, y)

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        end_point = (x, y)
        x1, y1 = start_point
        x2, y2 = end_point
        rect = (min(x1,x2), min(y1,y2), abs(x2-x1), abs(y2-y1))

        if mode == "ref":
            ref_rect = rect
            mode = "obj"
        else:
            obj_rect = rect

cv2.namedWindow("Live Messung")
cv2.setMouseCallback("Live Messung", mouse_callback)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    display = frame.copy()



    # ---------------- HINWEISE ----------------
    cv2.putText(display, "R: Reset Referenz | O: Reset Objekt | Q: Quit",
                (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,0), 2)




    # ---------------- REFERENZ ----------------
    if ref_rect:
        x, y, w, h = ref_rect
        cv2.rectangle(display, (x,y), (x+w,y+h), (0,255,0), 2)
        cv2.putText(display, "Referenz (iPhone)", (x,y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)



    # ---------------- OBJEKT ----------------
    if ref_rect and obj_rect:
        x, y, w, h = obj_rect
        cv2.rectangle(display, (x,y), (x+w,y+h), (0,0,255), 2)

        scale_x = IPHONE_WIDTH_MM / ref_rect[2]
        scale_y = IPHONE_HEIGHT_MM / ref_rect[3]

        obj_w_cm = (w * scale_x) / 10
        obj_h_cm = (h * scale_y) / 10

        cv2.putText(display, f"W: {obj_w_cm:.2f} cm",
                    (x, y-25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)
        cv2.putText(display, f"H: {obj_h_cm:.2f} cm",
                    (x, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)

    cv2.imshow("Live Messung", display)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('q'):
        break

    elif key == ord('r'):
        ref_rect = None
        obj_rect = None
        mode = "ref"

    elif key == ord('o'):
        obj_rect = None

cap.release()
cv2.destroyAllWindows()
