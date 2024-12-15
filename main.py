import cv2
import numpy as np
import cvzone
from cvzone.HandTrackingModule import HandDetector

cap = cv2.VideoCapture(0)
cap.set(3, 1280)  # Establecer resolución de cámara (Ancho)
cap.set(4, 720)  # Establecer resolución de cámara (Alto)

detector = HandDetector(maxHands=2)

# Cargar la imagen de fondo
imgBG = cv2.imread('Resources/image_listos.png')
height, width, _ = imgBG.shape

# Redimensionar la ventana para ajustarse al fondo
cv2.namedWindow("image1", cv2.WINDOW_NORMAL)
cv2.resizeWindow("image1", width, height)

video = cv2.VideoCapture('Resources/temporizador.mp4')



lower_green = np.array([50, 150, 50])
upper_green = np.array([90, 255, 255])



while True:
    succes, img = cap.read()  # Leer imagen de la cámara

    if not succes:
        break  # Si no se puede leer la imagen, salir del bucle

    # Cambiar el tamaño de la imagen de la cámara
    cam_width = 640  # Ancho deseado para la imagen de la cámara
    cam_height = 360  # Alto deseado para la imagen de la cámara (más pequeño para que no esté tan alta)

    imgScaled = cv2.resize(img, (cam_width, cam_height))

    # Añadir margen en la parte inferior (por ejemplo, 50 píxeles)
    margin_bottom = 25
    top_left_x = (width - cam_width) // 2  # Centrado horizontalmente
    top_left_y = height - cam_height - margin_bottom  # Añadir margen en la parte inferior

    bottom_right_y = top_left_y + imgScaled.shape[0]
    bottom_right_x = top_left_x + imgScaled.shape[1]

    hands, img = detector.findHands(imgScaled)

    if hands:
        rightfingers = detector.fingersUp(hands[0])  # Derecha es siempre el primer índice
        print("Right fingers: ", rightfingers)

        if len(hands) > 1:  # Verificar si hay una segunda mano detectada
            leftfingers = detector.fingersUp(hands[1])  # Izquierda es el segundo índice
            print("Left fingers: ", leftfingers)
    
    ret, frame = video.read()
    if not ret:
        video.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reiniciar el video si ha llegado al final
        ret, frame = video.read()
    
    # Convertir el frame a espacio de color HSV para el procesamiento de color
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Crear la máscara para el color verde
    mask = cv2.inRange(hsv, lower_green, upper_green)
    
    # Invertir la máscara para eliminar el verde
    mask_inv = cv2.bitwise_not(mask)
    
    # Aplicar la máscara al frame (esto elimina el verde)
    frame_no_green = cv2.bitwise_and(frame, frame, mask=mask_inv)

    # Escalar el número al tamaño que se quiere mostrar en la pantalla
    frame_resized = cv2.resize(frame_no_green, (cam_width, cam_height))
    
    top_left_y_timer = 0  # Y en la parte superior
    bottom_right_y_timer = top_left_y_timer + frame_resized.shape[0]

    # Aquí ponemos el temporizador en la parte superior
    imgBG[top_left_y_timer:bottom_right_y_timer, top_left_x:bottom_right_x] = frame_resized

    # Colocar la imagen escalada en el fondo
    imgBG[top_left_y:bottom_right_y, top_left_x:bottom_right_x] = imgScaled

    

    # Mostrar las imágenes
    cv2.imshow('image1', imgBG)

    # Salir del bucle si se presiona la tecla 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Liberar recursos
cap.release()
cv2.destroyAllWindows()
