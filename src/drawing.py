import cv2
import numpy as np
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
from datetime import datetime


# =====================================================
# AIR CANVAS 2.0
# Tkinter + OpenCV + NumPy
# =====================================================

# ---------------- KAMERA ----------------

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    raise SystemExit("Kamera acilamadi!")

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# ---------------- GENEL AYARLAR ----------------

root = tk.Tk()
root.title("AIR CANVAS 2.0")
root.state("zoomed")
root.minsize(1100, 750)
root.configure(bg="#15151F")

canvas = None
current_frame = None
current_mask = None

previous_x = None
previous_y = None

drawing_enabled = True
tool_mode = "pen"
neon_enabled = False

line_thickness = 6
eraser_thickness = 35

draw_color = (255, 0, 255)

background_mode = "camera"
background_color = (255, 255, 255)

undo_stack = []
redo_stack = []

last_tracking_point = None

# ---------------- NEON RENKLER ----------------
# OpenCV BGR formatı kullanılır.
normal_colors = [
    ("Mavi", (255, 0, 0), "#0000FF"),
    ("Kirmizi", (0, 0, 255), "#FF0000"),
    ("Yesil", (0, 255, 0), "#00CC00"),
    ("Sari", (0, 255, 255), "#FFFF00"),
    ("Mor", (180, 0, 180), "#800080"),
    ("Pembe", (180, 105, 255), "#FF69B4"),
    ("Turkuaz", (255, 255, 0), "#00FFFF"),
    ("Turuncu", (0, 140, 255), "#FF8C00"),
    ("Beyaz", (255, 255, 255), "#FFFFFF"),
]

neon_colors = [
    ("Neon Pembe", (180, 0, 255), "#FF00CC"),
    ("Fosforlu Yesil", (0, 255, 0), "#39FF14"),
    ("Neon Sari", (0, 255, 255), "#FFFF00"),
    ("Elektrik Moru", (255, 0, 255), "#BF00FF"),
    ("Neon Turkuaz", (255, 255, 0), "#00FFFF"),
    ("Elektrik Mavi", (255, 80, 0), "#0080FF"),
    ("Neon Turuncu", (0, 140, 255), "#FF8C00"),
]
# ---------------- HSV DEGERLERI ----------------

h_min = tk.IntVar(value=95)
h_max = tk.IntVar(value=125)
s_min = tk.IntVar(value=100)
s_max = tk.IntVar(value=255)
v_min = tk.IntVar(value=50)
v_max = tk.IntVar(value=255)

h2_min = tk.IntVar(value=85)
h2_max = tk.IntVar(value=125)
s2_min = tk.IntVar(value=120)
s2_max = tk.IntVar(value=255)
v2_min = tk.IntVar(value=40)
v2_max = tk.IntVar(value=255)


# =====================================================
# GECMIS ISLEMLERI
# =====================================================

def save_undo_state():

    if canvas is None:
        return

    undo_stack.append(canvas.copy())

    if len(undo_stack) > 30:
        undo_stack.pop(0)

    redo_stack.clear()


def undo():

    global canvas, previous_x, previous_y

    if undo_stack:
        redo_stack.append(canvas.copy())
        canvas = undo_stack.pop()

    previous_x = None
    previous_y = None


def redo():

    global canvas, previous_x, previous_y

    if redo_stack:
        undo_stack.append(canvas.copy())
        canvas = redo_stack.pop()

    previous_x = None
    previous_y = None


def clear_canvas():

    global canvas, previous_x, previous_y

    if canvas is not None and np.any(canvas):
        save_undo_state()
        canvas[:] = 0

    previous_x = None
    previous_y = None


# =====================================================
# RENK VE ARAC SECIMI
# =====================================================

def select_color(color, neon=False):

    global draw_color, tool_mode, neon_enabled
    global previous_x, previous_y

    draw_color = color
    neon_enabled = neon
    tool_mode = "pen"

    previous_x = None
    previous_y = None

def select_pen():
    global tool_mode, previous_x, previous_y
    tool_mode = "pen"
    previous_x = previous_y = None
    status_label.config(text="Kalem secildi")


def select_eraser():
    global tool_mode, previous_x, previous_y
    tool_mode = "eraser"
    previous_x = previous_y = None
    status_label.config(text="Silgi secildi")


def toggle_drawing():
    global drawing_enabled, previous_x, previous_y
    drawing_enabled = not drawing_enabled
    previous_x = previous_y = None
    drawing_button.config(
        text="Cizim: ACIK" if drawing_enabled else "Cizim: DURAKLATILDI"
    )
    status_label.config(
        text="Cizim devam ediyor" if drawing_enabled else "Cizim duraklatildi"
    )


def change_thickness(value):
    global line_thickness
    line_thickness = max(1, int(float(value)))
    thickness_label.config(text=f"Kalem boyutu: {line_thickness}")


def keyboard_color(event):
    key = event.keysym.lower()
    normal_keys = {"1": 0, "2": 1, "3": 2, "4": 3, "5": 4,
                   "6": 5, "7": 6, "8": 7, "9": 8}
    neon_keys = {"q": 0, "w": 1, "r": 2, "t": 3,
                 "y": 4, "u": 5, "i": 6}
    if key in normal_keys:
        select_color(normal_colors[normal_keys[key]][1], False)
        status_label.config(text=f"Normal renk: {normal_colors[normal_keys[key]][0]}")
    elif key in neon_keys:
        select_color(neon_colors[neon_keys[key]][1], True)
        status_label.config(text=f"Neon renk: {neon_colors[neon_keys[key]][0]}")


def keyboard_control(event):
    key = event.keysym.lower()
    if key == "space":
        toggle_drawing()
        return "break"
    elif key == "d":
        select_pen()
    elif key == "e":
        select_eraser()
    elif key == "s":
        save_drawing()
    elif key == "c":
        clear_canvas()
    elif key == "z":
        undo()
    elif key == "x":
        redo()
    elif key == "bracketleft":
        thickness_slider.set(max(1, thickness_slider.get() - 1))
    elif key == "bracketright":
        thickness_slider.set(min(30, thickness_slider.get() + 1))
    else:
        keyboard_color(event)


# =====================================================
# ARKA PLAN
# =====================================================

def change_background(mode, color=None):

    global background_mode, background_color

    background_mode = mode

    if color is not None:
        background_color = color

    status_label.config(text="Arka plan degistirildi")


# =====================================================
# KAYDETME
# =====================================================

def save_drawing():

    if canvas is None or current_frame is None:
        return

    if background_mode == "camera":
        output = current_frame.copy()
    else:
        output = np.full_like(current_frame, background_color)

    gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)

    _, mask = cv2.threshold(
        gray, 1, 255, cv2.THRESH_BINARY
    )

    output[mask > 0] = canvas[mask > 0]

    os.makedirs("screenshots", exist_ok=True)

    filename = datetime.now().strftime(
        "screenshots/air_canvas_%Y%m%d_%H%M%S.png"
    )

    cv2.imwrite(filename, output)

    status_label.config(text="Cizim kaydedildi!")
    messagebox.showinfo(
        "Air Canvas",
        f"Cizimin kaydedildi:\n{filename}"
    )


# =====================================================
# HSV MASKE OLUSTURMA
# =====================================================

def create_mask(frame):

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    lower1 = np.array([
        h_min.get(),
        s_min.get(),
        v_min.get()
    ])

    upper1 = np.array([
        h_max.get(),
        s_max.get(),
        v_max.get()
    ])

    lower2 = np.array([
        h2_min.get(),
        s2_min.get(),
        v2_min.get()
    ])

    upper2 = np.array([
        h2_max.get(),
        s2_max.get(),
        v2_max.get()
    ])

    mask1 = cv2.inRange(hsv, lower1, upper1)
    mask2 = cv2.inRange(hsv, lower2, upper2)

    mask = cv2.bitwise_or(mask1, mask2)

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

    return mask


# =====================================================
# RENK TAKIBI VE CIZIM
# =====================================================

def track_and_draw(frame, mask):

    global previous_x, previous_y
    global canvas, last_tracking_point

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    tracking_point = None

    if contours:
        largest = max(contours, key=cv2.contourArea)
        if cv2.contourArea(largest) > 500:
            moments = cv2.moments(largest)
            if moments["m00"] != 0:
                cx = int(moments["m10"] / moments["m00"])
                cy = int(moments["m01"] / moments["m00"])
                tracking_point = (cx, cy)

                if drawing_enabled:
                    if previous_x is None or previous_y is None:
                        save_undo_state()
                    elif tool_mode == "eraser":
                        cv2.line(
                            canvas, (previous_x, previous_y), (cx, cy),
                            (0, 0, 0), eraser_thickness
                        )
                    elif neon_enabled:
                        glow = np.zeros_like(canvas)
                        cv2.line(
                            glow, (previous_x, previous_y), (cx, cy),
                            draw_color, max(line_thickness * 2, 2)
                        )
                        glow = cv2.GaussianBlur(glow, (0, 0), 6)
                        canvas = cv2.addWeighted(canvas, 1.0, glow, 0.35, 0)
                        cv2.line(
                            canvas, (previous_x, previous_y), (cx, cy),
                            draw_color, line_thickness
                        )
                    else:
                        cv2.line(
                            canvas, (previous_x, previous_y), (cx, cy),
                            draw_color, line_thickness
                        )

                previous_x, previous_y = cx, cy
            else:
                previous_x = previous_y = None
        else:
            previous_x = previous_y = None
    else:
        previous_x = previous_y = None

    last_tracking_point = tracking_point
    return tracking_point


# =====================================================
# CIZIM ALANINI HAZIRLA
# =====================================================

def prepare_display(frame, mask):

    global canvas

    if background_mode == "camera":
        display = frame.copy()
    else:
        display = np.full_like(frame, background_color)

    gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)

    _, drawing_mask = cv2.threshold(
        gray,
        1,
        255,
        cv2.THRESH_BINARY
    )

    display[drawing_mask > 0] = canvas[drawing_mask > 0]

    return display


# =====================================================
# TKINTER ARAYUZU
# =====================================================

# Ana baslik

header = tk.Frame(
    root,
    bg="#202033",
    height=75
)

header.pack(fill="x")
header.pack_propagate(False)

title = tk.Label(
    header,
    text="AIR CANVAS",
    font=("Segoe UI", 24, "bold"),
    fg="#FF4FD8",
    bg="#202033"
)

title.pack(side="left", padx=25, pady=12)

subtitle = tk.Label(
    header,
    text="REAL-TIME VIRTUAL DRAWING STUDIO",
    font=("Segoe UI", 10),
    fg="#A5A5C5",
    bg="#202033"
)

subtitle.pack(side="left", padx=10)


# Ana govde

main_frame = tk.Frame(
    root,
    bg="#15151F"
)

main_frame.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=15
)

# Sol taraf: kamera ve cizim

left_panel = tk.Frame(
    main_frame,
    bg="#202033",
    highlightbackground="#34344D",
    highlightthickness=1
)

left_panel.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(0, 15)
)

camera_title = tk.Label(
    left_panel,
    text="CANVAS / LIVE CAMERA",
    font=("Segoe UI", 12, "bold"),
    fg="#FFFFFF",
    bg="#202033"
)

camera_title.pack(anchor="w", padx=15, pady=12)

video_label = tk.Label(
    left_panel,
    bg="#090912"
)

video_label.pack(
    fill="both",
    expand=True,
    padx=12,
    pady=(0, 12)
)


# Sag taraf: kaydirilabilir kontrol paneli

right_container = tk.Frame(
    main_frame,
    bg="#202033",
    width=390
)

right_container.pack(
    side="right",
    fill="y"
)

right_container.pack_propagate(False)

panel_canvas = tk.Canvas(
    right_container,
    bg="#202033",
    highlightthickness=0
)

panel_scrollbar = tk.Scrollbar(
    right_container,
    orient="vertical",
    command=panel_canvas.yview
)

panel_scrollbar.pack(side="right", fill="y")
panel_canvas.pack(side="left", fill="both", expand=True)

panel_canvas.configure(
    yscrollcommand=panel_scrollbar.set
)

right_panel = tk.Frame(
    panel_canvas,
    bg="#202033",
    highlightbackground="#34344D",
    highlightthickness=1
)

panel_window = panel_canvas.create_window(
    (0, 0),
    window=right_panel,
    anchor="nw"
)

def update_panel_scroll(event):
    panel_canvas.configure(
        scrollregion=panel_canvas.bbox("all")
    )

def resize_panel(event):
    panel_canvas.itemconfigure(
        panel_window,
        width=event.width
    )

right_panel.bind(
    "<Configure>",
    update_panel_scroll
)

panel_canvas.bind(
    "<Configure>",
    resize_panel
)
def section_title(text):

    return tk.Label(
        right_panel,
        text=text,
        font=("Segoe UI", 11, "bold"),
        fg="#FF4FD8",
        bg="#202033"
    )


# ---------------- NORMAL RENK PALETI ----------------

section_title("NORMAL COLOR PALETTE").pack(
    anchor="w",
    padx=15,
    pady=(15, 8)
)

normal_color_frame = tk.Frame(
    right_panel,
    bg="#202033"
)

normal_color_frame.pack(fill="x", padx=12)

for i, (name, color, hex_color) in enumerate(normal_colors):

    tk.Button(
        normal_color_frame,
        bg=hex_color,
        activebackground=hex_color,
        width=5,
        height=2,
        relief="flat",
        bd=0,
        cursor="hand2",
        command=lambda c=color: select_color(c, False)
    ).grid(
        row=i // 3,
        column=i % 3,
        padx=5,
        pady=5,
        sticky="ew"
    )

for col in range(3):
    normal_color_frame.grid_columnconfigure(col, weight=1)


# ---------------- NEON RENK PALETI ----------------

section_title("NEON COLOR PALETTE").pack(
    anchor="w",
    padx=15,
    pady=(18, 8)
)

neon_color_frame = tk.Frame(
    right_panel,
    bg="#202033"
)

neon_color_frame.pack(fill="x", padx=12)

for i, (name, color, hex_color) in enumerate(neon_colors):

    tk.Button(
        neon_color_frame,
        bg=hex_color,
        activebackground=hex_color,
        width=5,
        height=2,
        relief="flat",
        bd=0,
        cursor="hand2",
        command=lambda c=color: select_color(c, True)
    ).grid(
        row=i // 3,
        column=i % 3,
        padx=5,
        pady=5,
        sticky="ew"
    )

for col in range(3):
    neon_color_frame.grid_columnconfigure(col, weight=1)


# ---------------- CIZIM ARACLARI ----------------

section_title("DRAWING TOOLS").pack(
    anchor="w",
    padx=15,
    pady=(18, 8)
)

tools_frame = tk.Frame(
    right_panel,
    bg="#202033"
)

tools_frame.pack(fill="x", padx=12)

def create_button(parent, text, command, color="#35354D"):

    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg="white",
        activebackground="#FF4FD8",
        activeforeground="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=8,
        pady=9
    )


create_button(
    tools_frame,
    "Kalem",
    select_pen,
    "#37375A"
).grid(row=0, column=0, padx=4, pady=4, sticky="ew")

create_button(
    tools_frame,
    "Silgi",
    select_eraser,
    "#37375A"
).grid(row=0, column=1, padx=4, pady=4, sticky="ew")

tools_frame.grid_columnconfigure(0, weight=1)
tools_frame.grid_columnconfigure(1, weight=1)


# Kalem boyutu

section_title("BRUSH SIZE").pack(
    anchor="w",
    padx=15,
    pady=(18, 5)
)

thickness_label = tk.Label(
    right_panel,
    text="Kalem boyutu: 6",
    fg="#FFFFFF",
    bg="#202033",
    font=("Segoe UI", 9)
)

thickness_label.pack(anchor="w", padx=15)

thickness_slider = tk.Scale(
    right_panel,
    from_=1,
    to=30,
    orient="horizontal",
    variable=tk.IntVar(value=6),
    command=change_thickness,
    bg="#202033",
    fg="white",
    troughcolor="#FF4FD8",
    highlightthickness=0
)

thickness_slider.pack(fill="x", padx=15)


# ---------------- ARKA PLAN ----------------

section_title("BACKGROUND").pack(
    anchor="w",
    padx=15,
    pady=(15, 5)
)

background_frame = tk.Frame(
    right_panel,
    bg="#202033"
)

background_frame.pack(fill="x", padx=12)


create_button(
    background_frame,
    "Kamera",
    lambda: change_background("camera")
).grid(row=0, column=0, padx=3, pady=3, sticky="ew")

create_button(
    background_frame,
    "Beyaz",
    lambda: change_background("solid", (255, 255, 255))
).grid(row=0, column=1, padx=3, pady=3, sticky="ew")

create_button(
    background_frame,
    "Siyah",
    lambda: change_background("solid", (0, 0, 0))
).grid(row=0, column=2, padx=3, pady=3, sticky="ew")

create_button(
    background_frame,
    "Pembe",
    lambda: change_background("solid", (203, 192, 255))
).grid(row=1, column=0, padx=3, pady=3, sticky="ew")

create_button(
    background_frame,
    "Mavi",
    lambda: change_background("solid", (255, 200, 150))
).grid(row=1, column=1, padx=3, pady=3, sticky="ew")

for col in range(3):
    background_frame.grid_columnconfigure(col, weight=1)


# ---------------- ISLEM BUTONLARI ----------------

section_title("ACTIONS").pack(
    anchor="w",
    padx=15,
    pady=(15, 5)
)

actions_frame = tk.Frame(
    right_panel,
    bg="#202033"
)

actions_frame.pack(fill="x", padx=12)

create_button(
    actions_frame,
    "Geri Al",
    undo
).grid(row=0, column=0, padx=3, pady=3, sticky="ew")

create_button(
    actions_frame,
    "Ileri Al",
    redo
).grid(row=0, column=1, padx=3, pady=3, sticky="ew")

create_button(
    actions_frame,
    "Temizle",
    clear_canvas,
    "#803A50"
).grid(row=1, column=0, padx=3, pady=3, sticky="ew")

create_button(
    actions_frame,
    "Kaydet",
    save_drawing,
    "#236B57"
).grid(row=1, column=1, padx=3, pady=3, sticky="ew")

actions_frame.grid_columnconfigure(0, weight=1)
actions_frame.grid_columnconfigure(1, weight=1)


# ---------------- CIZIM DURUMU ----------------

drawing_button = create_button(
    right_panel,
    "Cizim: ACIK",
    toggle_drawing,
    "#563C80"
)

drawing_button.pack(
    fill="x",
    padx=15,
    pady=(10, 5)
)


# ---------------- HSV AYARLARI ----------------

section_title("HSV CALIBRATION").pack(
    anchor="w",
    padx=15,
    pady=(12, 5)
)

hsv_frame = tk.Frame(
    right_panel,
    bg="#202033"
)

hsv_frame.pack(
    fill="x",
    padx=10
)


def create_hsv_slider(parent, text, variable):

    row = tk.Frame(
        parent,
        bg="#202033"
    )

    row.pack(fill="x", pady=1)

    tk.Label(
        row,
        text=text,
        width=7,
        anchor="w",
        font=("Segoe UI", 8),
        fg="#FFFFFF",
        bg="#202033"
    ).pack(side="left")

    tk.Scale(
        row,
        from_=0,
        to=255 if "H" not in text else 179,
        orient="horizontal",
        variable=variable,
        showvalue=True,
        length=210,
        bg="#202033",
        fg="white",
        troughcolor="#454565",
        highlightthickness=0
    ).pack(side="left", fill="x", expand=True)


create_hsv_slider(hsv_frame, "H Min", h_min)
create_hsv_slider(hsv_frame, "H Max", h_max)
create_hsv_slider(hsv_frame, "S Min", s_min)
create_hsv_slider(hsv_frame, "S Max", s_max)
create_hsv_slider(hsv_frame, "V Min", v_min)
create_hsv_slider(hsv_frame, "V Max", v_max)

create_hsv_slider(hsv_frame, "H2 Min", h2_min)
create_hsv_slider(hsv_frame, "H2 Max", h2_max)
create_hsv_slider(hsv_frame, "S2 Min", s2_min)
create_hsv_slider(hsv_frame, "S2 Max", s2_max)
create_hsv_slider(hsv_frame, "V2 Min", v2_min)
create_hsv_slider(hsv_frame, "V2 Max", v2_max)


# ---------------- MASKE ON IZLEME ----------------

section_title("COLOR DETECTION MASK").pack(
    anchor="w",
    padx=15,
    pady=(10, 5)
)

mask_label = tk.Label(
    right_panel,
    bg="#090912",
    width=35,
    height=7
)

mask_label.pack(
    fill="x",
    padx=15,
    pady=(0, 8)
)


# ---------------- DURUM ----------------

status_label = tk.Label(
    right_panel,
    text="Sistem hazir",
    font=("Segoe UI", 9),
    fg="#39FF14",
    bg="#202033"
)

status_label.pack(
    anchor="w",
    padx=15,
    pady=5
)


# =====================================================
# ANA GORUNTU GUNCELLEME
# =====================================================

def update_camera():

    global canvas, current_frame, current_mask

    ret, frame = camera.read()

    if not ret:
        root.after(20, update_camera)
        return

    frame = cv2.flip(frame, 1)

    # Cizim alanini olustur
    if canvas is None:
        canvas = np.zeros_like(frame)

    current_frame = frame.copy()

    # Maske olustur
    mask = create_mask(frame)
    current_mask = mask.copy()

    # Nesne takibi
    tracking_point = track_and_draw(frame, mask)

    # Goruntuyu hazirla
    display = prepare_display(frame, mask)

    if tracking_point is not None:

        cv2.circle(
            display,
            tracking_point,
            8,
            (0, 255, 0),
            -1
        )

    # Kamera goruntusunu arayuze aktar
    display_rgb = cv2.cvtColor(
        display,
        cv2.COLOR_BGR2RGB
    )

    image = Image.fromarray(display_rgb)

    image_width = video_label.winfo_width()
    image_height = video_label.winfo_height()

    if image_width > 1 and image_height > 1:

        image.thumbnail(
            (image_width, image_height),
            Image.Resampling.LANCZOS
        )

    photo = ImageTk.PhotoImage(image=image)

    video_label.configure(image=photo)
    video_label.image = photo

    # Maske on izlemesini guncelle
    mask_image = Image.fromarray(mask)

    mask_image.thumbnail(
        (330, 110),
        Image.Resampling.LANCZOS
    )

    mask_photo = ImageTk.PhotoImage(mask_image)

    mask_label.configure(image=mask_photo)
    mask_label.image = mask_photo

    root.after(15, update_camera)


# =====================================================
# KAPATMA
# =====================================================

def close_application():

    camera.release()
    root.destroy()


root.protocol(
    "WM_DELETE_WINDOW",
    close_application
)

# Kamerayi baslat
root.after(100, update_camera)

# Klavye kisayollari: SPACE durdur/devam, D kalem, E silgi,
# 1-9 normal renkler, Q/W/R/T/Y/U/I neon renkler,
# S kaydet, C temizle, Z geri al, X ileri al.
root.bind_all("<KeyPress>", keyboard_control)
root.focus_set()

root.mainloop()
