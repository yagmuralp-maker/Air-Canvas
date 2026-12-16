import cv2
import numpy as np
import os
from datetime import datetime

# -------------------- KAMERA --------------------

kamera = cv2.VideoCapture(0)

if not kamera.isOpened():
    print("Kamera acilamadi!")
    raise SystemExit

previous_x = None
previous_y = None
canvas = None
frame = None

drawing_enabled = True
draw_color = (255, 0, 0)

tool_mode = "pen"
line_thickness = 5
eraser_thickness = 30

background_mode = "camera"
background_color = (255, 255, 255)

undo_stack = []
redo_stack = []

# -------------------- ARAYUZ AYARLARI --------------------

toolbar_height = 105
window_name = "Air Canvas"

colors = [
    ("Mavi", (255, 0, 0)),
    ("Kirmizi", (0, 0, 255)),
    ("Yesil", (0, 255, 0)),
    ("Sari", (0, 255, 255)),
    ("Mor", (255, 0, 255)),
    ("Beyaz", (255, 255, 255)),
    ("Pembe", (180, 0, 255))
]

backgrounds = [
    ("Kamera", "camera", None),
    ("Beyaz", "solid", (255, 255, 255)),
    ("Siyah", "solid", (0, 0, 0)),
    ("Pembe", "solid", (203, 192, 255)),
    ("Mavi", "solid", (255, 200, 150))
]

background_index = 0


# -------------------- GECMIS KAYDI --------------------

def save_undo_state():
    undo_stack.append(canvas.copy())

    if len(undo_stack) > 30:
        undo_stack.pop(0)

    redo_stack.clear()


# -------------------- CIZIMI KAYDET --------------------

def save_drawing():

    if background_mode == "camera":
        save_frame = frame.copy()
    else:
        save_frame = np.full_like(frame, background_color)

    gray_canvas = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)

    _, save_mask = cv2.threshold(
        gray_canvas, 1, 255, cv2.THRESH_BINARY
    )

    save_frame[save_mask > 0] = canvas[save_mask > 0]

    os.makedirs("screenshots", exist_ok=True)

    filename = datetime.now().strftime(
        "screenshots/air_canvas_%Y%m%d_%H%M%S.png"
    )

    cv2.imwrite(filename, save_frame)

    print("Cizim kaydedildi:", filename)


# -------------------- FARE BUTONLARI --------------------

def mouse_callback(event, x, y, flags, param):

    global draw_color, tool_mode
    global line_thickness
    global background_mode, background_color
    global background_index
    global canvas
    global previous_x, previous_y
    global undo_stack, redo_stack

    if event != cv2.EVENT_LBUTTONDOWN:
        return

    # Renk secimi
    if 5 <= y <= 45:

        for i, (name, color) in enumerate(colors):

            x1 = 10 + i * 45
            x2 = x1 + 35

            if x1 <= x <= x2:
                draw_color = color
                tool_mode = "pen"
                previous_x = None
                previous_y = None
                return

    # Alt satir butonlari
    if 55 <= y <= 100:

        if 5 <= x <= 65:
            tool_mode = "pen"

        elif 70 <= x <= 130:
            tool_mode = "eraser"

        elif 135 <= x <= 190:
            line_thickness = max(1, line_thickness - 2)

        elif 195 <= x <= 250:
            line_thickness = min(30, line_thickness + 2)

        elif 255 <= x <= 325:

            background_index = (
                background_index + 1
            ) % len(backgrounds)

            _, background_mode, background_color = backgrounds[
                background_index
            ]

        elif 330 <= x <= 385:

            if undo_stack:
                redo_stack.append(canvas.copy())
                canvas = undo_stack.pop()

        elif 390 <= x <= 445:

            if redo_stack:
                undo_stack.append(canvas.copy())
                canvas = redo_stack.pop()

        elif 450 <= x <= 510:

            if np.any(canvas):
                save_undo_state()
                canvas[:] = 0

        elif 515 <= x <= 635:
            save_drawing()

    previous_x = None
    previous_y = None


# -------------------- ARAYUZ CIZIMI --------------------

def draw_toolbar(image):

    h, w = image.shape[:2]

    toolbar = np.full(
        (toolbar_height, w, 3),
        (45, 45, 45),
        dtype=np.uint8
    )

    cv2.putText(
        toolbar,
        "RENKLER",
        (10, 13),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.35,
        (255, 255, 255),
        1
    )

    # Renk kutulari
    for i, (name, color) in enumerate(colors):

        x1 = 10 + i * 45

        cv2.rectangle(
            toolbar,
            (x1, 19),
            (x1 + 35, 44),
            color,
            -1
        )

        if color == draw_color:

            cv2.rectangle(
                toolbar,
                (x1 - 2, 17),
                (x1 + 37, 46),
                (255, 255, 255),
                2
            )

    # Butonlar
    buttons = [
        ("Kalem", 5, 65),
        ("Silgi", 70, 130),
        ("Boyut-", 135, 190),
        ("Boyut+", 195, 250),
        ("Arka Fon", 255, 325),
        ("Geri", 330, 385),
        ("Ileri", 390, 445),
        ("Temizle", 450, 510),
        ("Kaydet", 515, 635)
    ]

    for label, x1, x2 in buttons:

        cv2.rectangle(
            toolbar,
            (x1, 58),
            (x2, 96),
            (80, 80, 80),
            -1
        )

        cv2.rectangle(
            toolbar,
            (x1, 58),
            (x2, 96),
            (180, 180, 180),
            1
        )

        cv2.putText(
            toolbar,
            label,
            (x1 + 5, 82),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (255, 255, 255),
            1
        )

    return np.vstack((toolbar, image))


# -------------------- PENCERELER --------------------

cv2.namedWindow(window_name)
cv2.setMouseCallback(window_name, mouse_callback)

cv2.namedWindow("HSV Ayarlari", cv2.WINDOW_NORMAL)
cv2.resizeWindow("HSV Ayarlari", 450, 700)
cv2.moveWindow("HSV Ayarlari", 20, 20)

# Birinci HSV araligi
cv2.createTrackbar(
    "H Min", "HSV Ayarlari", 95, 179, lambda x: None
)
cv2.createTrackbar(
    "H Max", "HSV Ayarlari", 125, 179, lambda x: None
)
cv2.createTrackbar(
    "S Min", "HSV Ayarlari", 100, 255, lambda x: None
)
cv2.createTrackbar(
    "S Max", "HSV Ayarlari", 255, 255, lambda x: None
)
cv2.createTrackbar(
    "V Min", "HSV Ayarlari", 50, 255, lambda x: None
)
cv2.createTrackbar(
    "V Max", "HSV Ayarlari", 255, 255, lambda x: None
)

# Ikinci HSV araligi
cv2.createTrackbar(
    "H2 Min", "HSV Ayarlari", 85, 179, lambda x: None
)
cv2.createTrackbar(
    "H2 Max", "HSV Ayarlari", 125, 179, lambda x: None
)
cv2.createTrackbar(
    "S2 Min", "HSV Ayarlari", 70, 255, lambda x: None
)
cv2.createTrackbar(
    "S2 Max", "HSV Ayarlari", 255, 255, lambda x: None
)
cv2.createTrackbar(
    "V2 Min", "HSV Ayarlari", 40, 255, lambda x: None
)
cv2.createTrackbar(
    "V2 Max", "HSV Ayarlari", 255, 255, lambda x: None
)


# -------------------- ANA DONGU --------------------

try:

    while True:

        ret, frame = kamera.read()

        if not ret:
            print("Kamera goruntusu alinamadi!")
            break

        frame = cv2.flip(frame, 1)

        if canvas is None:
            canvas = np.zeros_like(frame)

        # HSV DONUSUMU
        hsv = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2HSV
        )

        # Birinci HSV degerleri
        h_min = cv2.getTrackbarPos("H Min", "HSV Ayarlari")
        h_max = cv2.getTrackbarPos("H Max", "HSV Ayarlari")
        s_min = cv2.getTrackbarPos("S Min", "HSV Ayarlari")
        s_max = cv2.getTrackbarPos("S Max", "HSV Ayarlari")
        v_min = cv2.getTrackbarPos("V Min", "HSV Ayarlari")
        v_max = cv2.getTrackbarPos("V Max", "HSV Ayarlari")

        lower_color = np.array([h_min, s_min, v_min])
        upper_color = np.array([h_max, s_max, v_max])

        mask1 = cv2.inRange(
            hsv,
            lower_color,
            upper_color
        )

        # Ikinci HSV degerleri
        h2_min = cv2.getTrackbarPos("H2 Min", "HSV Ayarlari")
        h2_max = cv2.getTrackbarPos("H2 Max", "HSV Ayarlari")
        s2_min = cv2.getTrackbarPos("S2 Min", "HSV Ayarlari")
        s2_max = cv2.getTrackbarPos("S2 Max", "HSV Ayarlari")
        v2_min = cv2.getTrackbarPos("V2 Min", "HSV Ayarlari")
        v2_max = cv2.getTrackbarPos("V2 Max", "HSV Ayarlari")

        lower_color2 = np.array([h2_min, s2_min, v2_min])
        upper_color2 = np.array([h2_max, s2_max, v2_max])

        mask2 = cv2.inRange(
            hsv,
            lower_color2,
            upper_color2
        )

        # Maskeleri birlestir
        mask = cv2.bitwise_or(mask1, mask2)

        # Morfolojik temizleme
        kernel = np.ones((5, 5), np.uint8)

        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_OPEN,
            kernel
        )

        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_CLOSE,
            kernel
        )

        cv2.imshow("Renk Algilama Maskesi", mask)

        # Kontur bulma
        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        tracking_point = None

        if contours:

            largest_contour = max(
                contours,
                key=cv2.contourArea
            )

            area = cv2.contourArea(largest_contour)

            if area > 500:

                M = cv2.moments(largest_contour)

                if M["m00"] != 0:

                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])

                    tracking_point = (cx, cy)

                    if drawing_enabled:

                        if previous_x is None:
                            save_undo_state()

                        else:

                            if tool_mode == "pen":
                                color = draw_color
                                thickness = line_thickness
                            else:
                                color = (0, 0, 0)
                                thickness = eraser_thickness

                            cv2.line(
                                canvas,
                                (previous_x, previous_y),
                                (cx, cy),
                                color,
                                thickness
                            )

                        previous_x = cx
                        previous_y = cy

                    else:
                        previous_x = None
                        previous_y = None

                else:
                    previous_x = None
                    previous_y = None

            else:
                previous_x = None
                previous_y = None

        else:
            previous_x = None
            previous_y = None

        # ARKA PLAN
        if background_mode == "camera":
            display_frame = frame.copy()
        else:
            display_frame = np.full_like(
                frame,
                background_color
            )

        # TAKIP NOKTASI
        if tracking_point is not None:

            cv2.circle(
                display_frame,
                tracking_point,
                7,
                (0, 255, 0),
                -1
            )

        # CIZIMLERI GOSTER
        gray_canvas = cv2.cvtColor(
            canvas,
            cv2.COLOR_BGR2GRAY
        )

        _, drawing_mask = cv2.threshold(
            gray_canvas,
            1,
            255,
            cv2.THRESH_BINARY
        )

        result = display_frame.copy()
        result[drawing_mask > 0] = canvas[drawing_mask > 0]

        # DURUM BILGILERI
        if drawing_enabled:
            status = "KALEM: ACIK"
            status_color = (0, 255, 0)
        else:
            status = "KALEM: KAPALI"
            status_color = (0, 0, 255)

        cv2.putText(
            result,
            status,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            status_color,
            2
        )

        tool_text = (
            f"MOD: {tool_mode.upper()} | "
            f"KALINLIK: {line_thickness}"
        )

        cv2.putText(
            result,
            tool_text,
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2
        )

        # ARAYUZU EKLE
        final_image = draw_toolbar(result)

        cv2.imshow(
            window_name,
            final_image
        )

        key = cv2.waitKey(1) & 0xFF

        # KLAVYE KISAYOLLARI

        if key == ord("1"):
            draw_color = colors[0][1]

        elif key == ord("2"):
            draw_color = colors[1][1]

        elif key == ord("3"):
            draw_color = colors[2][1]

        elif key == ord("4"):
            draw_color = colors[3][1]

        elif key == ord("5"):
            draw_color = colors[4][1]

        elif key == ord("6"):
            draw_color = colors[5][1]

        elif key == ord("7"):
            draw_color = colors[6][1]

        elif key == ord("8"):
            background_mode = "solid"
            background_color = (255, 255, 255)

        elif key == ord("9"):
            background_mode = "solid"
            background_color = (0, 0, 0)

        elif key == ord("0"):
            background_mode = "solid"
            background_color = (203, 192, 255)

        elif key == ord("-"):
            background_mode = "solid"
            background_color = (255, 200, 150)

        elif key == ord("="):
            background_mode = "camera"

        elif key == ord("e"):
            tool_mode = "eraser"
            previous_x = None
            previous_y = None

        elif key == ord("d"):
            tool_mode = "pen"
            previous_x = None
            previous_y = None

        elif key == ord("]"):
            line_thickness = min(line_thickness + 2, 30)

        elif key == ord("["):
            line_thickness = max(line_thickness - 2, 1)

        elif key == ord(" "):
            drawing_enabled = not drawing_enabled
            previous_x = None
            previous_y = None

        elif key == ord("z"):

            if undo_stack:
                redo_stack.append(canvas.copy())
                canvas = undo_stack.pop()

            previous_x = None
            previous_y = None

        elif key == ord("y"):

            if redo_stack:
                undo_stack.append(canvas.copy())
                canvas = redo_stack.pop()

            previous_x = None
            previous_y = None

        elif key == ord("c"):

            if np.any(canvas):
                save_undo_state()
                canvas[:] = 0

            previous_x = None
            previous_y = None

        elif key == ord("s"):
            save_drawing()

        elif key == ord("q"):
            break

finally:

    kamera.release()
    cv2.destroyAllWindows()

    print("Air Canvas kapatildi.")