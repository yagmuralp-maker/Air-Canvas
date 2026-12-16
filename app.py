import cv2

# Kamerayı başlat
kamera = cv2.VideoCapture(0)

while True:
    ret, frame = kamera.read()

    if not ret:
        print("Kameradan görüntü alınamadı!")
        break
    frame = cv2.flip(frame, 1)
    # Görüntüyü ekranda göster
    cv2.imshow("Air Canvas - Kamera Testi", frame)

    # Q tuşuna basıldığında kamerayı kapat
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Kamerayı serbest bırak
kamera.release()
cv2.destroyAllWindows()