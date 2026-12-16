
import cv2
import numpy as np

kamera = cv2.VideoCapture(0)

while True:
    ret, frame = kamera.read()

    if not ret:
        print("Kameradan görüntü alınamadı!")
        break

    frame = cv2.flip(frame, 1)

    # Görüntüyü HSV renk uzayına dönüştür
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Mavi rengin alt ve üst sınırları
    lower_blue = np.array([95, 100, 50])
    upper_blue = np.array([125, 255, 255])

    # Mavi renk maskesi oluştur
    mask = cv2.inRange(hsv, lower_blue, upper_blue)

    # Gürültü temizleme
    kernel = np.ones((5, 5), np.uint8)

    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    # Mavi nesneyi bul
    contours, _ = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    for contour in contours:
        area = cv2.contourArea(contour)

        if area > 500:

            # Nesnenin sınırlarını bul
            x, y, w, h = cv2.boundingRect(contour)

            # Nesnenin merkez koordinatlarını hesapla
            M = cv2.moments(contour)

            if M["m00"] != 0:
                cx = int(M["m10"] / M["m00"])
                cy = int(M["m01"] / M["m00"])

                # Merkez noktasını göster
                cv2.circle(frame, (cx, cy), 7, (0, 255, 0), -1)

                # Koordinatları ekrana yazdır
                cv2.putText(
                    frame,
                    f"X: {cx}, Y: {cy}",
                    (cx + 15, cy),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

            # Nesnenin etrafına dikdörtgen çiz
            cv2.rectangle(
                frame, (x, y), (x + w, y + h), (255, 0, 0), 2
            )

    cv2.imshow("Air Canvas - Mavi Renk Algilama", frame)
    cv2.imshow("Mavi Renk Maskesi", mask)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

kamera.release()
cv2.destroyAllWindows()