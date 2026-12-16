
import cv2
import numpy as np

# Kamerayı başlat
kamera = cv2.VideoCapture(0)

# Önceki konum
previous_x = None
previous_y = None

while True:

    ret, frame = kamera.read()

    if not ret:
        print("Kameradan görüntü alınamadı!")
        break

    # Görüntüyü aynala
    frame = cv2.flip(frame, 1)

    # HSV renk uzayına dönüştür
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Mavi renk sınırları
    lower_blue = np.array([95, 100, 50])
    upper_blue = np.array([125, 255, 255])

    # Maske oluştur
    mask = cv2.inRange(hsv, lower_blue, upper_blue)

    # Gürültü temizleme
    kernel = np.ones((5, 5), np.uint8)

    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    # Konturları bul
    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    # En büyük nesneyi seç
    if contours:

        largest_contour = max(contours, key=cv2.contourArea)

        area = cv2.contourArea(largest_contour)

        if area > 500:

            # Nesnenin merkezini hesapla
            M = cv2.moments(largest_contour)

            if M["m00"] != 0:

                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])

                # Merkez noktasını göster
                cv2.circle(
                    frame,
                    (cx, cy),
                    8,
                    (0, 255, 0),
                    -1
                )

                # Hareket çizgisi
                if previous_x is not None:

                    cv2.line(
                        frame,
                        (previous_x, previous_y),
                        (cx, cy),
                        (255, 0, 255),
                        3
                    )

                # Önceki konumu güncelle
                previous_x = cx
                previous_y = cy

                # Koordinatları göster
                cv2.putText(
                    frame,
                    f"X: {cx} Y: {cy}",
                    (cx + 15, cy),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

    # Görüntüleri göster
    cv2.imshow("Air Canvas - Nesne Takibi", frame)
    cv2.imshow("Renk Maskesi", mask)

    # Q ile çıkış
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

kamera.release()
cv2.destroyAllWindows()
