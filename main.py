import cv2
import numpy as np
from cvzone.HandTrackingModule import HandDetector
from PIL import Image, ImageSequence

cap = cv2.VideoCapture(0)
cap.set(3, 1280)  # Establecer resolución de cámara (Ancho)
cap.set(4, 720)  # Establecer resolución de cámara (Alto)

detector = HandDetector(maxHands=2)

hands_inizializado = False  # Variable para controlar si las manos se han detectado
rightHand = None
leftHand = None
rightfingers = []
leftfingers = []



# Cargar la imagen de fondo
imgBG_original = cv2.imread('Resources/image_listos.png')
height, width, _ = imgBG_original.shape

# Redimensionar la ventana para ajustarse al fondo
cv2.namedWindow("image1", cv2.WINDOW_NORMAL)
cv2.resizeWindow("image1", width, height)

gif_path = "Resources/temporizador.gif"
gif = Image.open(gif_path)

# Extraer frames del GIF
gif_frames = []
for frame in ImageSequence.Iterator(gif):
    gif_frames.append(frame.convert("RGBA"))  # Convertir a RGBA para manejar la transparencia

frame_count = len(gif_frames)
current_frame = 0
gif_launched = False  # Variable para controlar si el GIF ya fue lanzado
gif_finished = False  # Variable para controlar si el GIF ya ha finalizado
should_shoot = False  # Variable para controlar si el GIF debe disparar
custom_background = False  # Variable para controlar si se debe usar un fondo personalizado
winner = " "  # Variable para almacenar el ganador


def lanzar_gif(imgBG):
    global current_frame, gif_launched, gif_finished, should_shoot, custom_background

    frames_per_second = frame_count / 4 
    frames_to_pass = int(frames_per_second * 3.9)

    if current_frame == frames_to_pass and not gif_finished and not should_shoot:
        should_shoot = True
        print("¡YA!")
        return imgBG

    # Cargar el frame actual del GIF
    gif_frame = gif_frames[current_frame]
    current_frame = (current_frame + 1) % frame_count  # Avanzar al siguiente frame

    # Convertir el frame del GIF a un formato compatible con OpenCV
    gif_frame_np = np.array(gif_frame)  # Convertir a NumPy
    b, g, r, a = cv2.split(gif_frame_np)  # Separar los canales B, G, R, A (Alpha)
    overlay = cv2.merge((b, g, r))  # Combinar canales B, G, R en una imagen
    mask = a  # Usar el canal Alpha como máscara

    # Redimensionar el GIF al tamaño deseado
    gif_width, gif_height = 600, 400  # Tamaño deseado para el GIF
    overlay_resized = cv2.resize(overlay, (gif_width, gif_height))
    mask_resized = cv2.resize(mask, (gif_width, gif_height))

    # Posicionar el GIF en la parte superior central del fondo
    gif_top_left_x = (width - gif_width) // 2
    gif_top_left_y = 10
    gif_bottom_right_x = gif_top_left_x + gif_width
    gif_bottom_right_y = gif_top_left_y + gif_height

    # Aplicar el GIF sobre el fondo usando la máscara
    for c in range(3):  # Iterar sobre canales (B, G, R)
        imgBG[gif_top_left_y:gif_bottom_right_y, gif_top_left_x:gif_bottom_right_x, c] = \
            imgBG[gif_top_left_y:gif_bottom_right_y, gif_top_left_x:gif_bottom_right_x, c] * (1 - mask_resized / 255.0) + \
            overlay_resized[:, :, c] * (mask_resized / 255.0)
    
    # Si se llegó al último frame, parar el GIF
    if current_frame == 0:
        gif_finished = True
        gif_launched = False  # Reiniciar la variable para no repetir el GIF

    return imgBG

def shoot(rightfingers, leftfingers):
    global gif_finished, imgBG, should_shoot, custom_background, winner, gif_launched
    print("EMPIEZA EL DUELO")
    print(winner)
    if winner == " " and rightfingers == [1, 0, 0, 1, 1]:
            print("¡El jugador de la derecha ganó!")
            winner = "Derecha"
    elif winner == " " and leftfingers == [1, 0, 0, 1, 1]:
            print("¡El jugador de la izquierda ganó!")
            winner = "Izquierda"
    gif_launched = False
    should_shoot = False
    custom_background = True


while True:
    success, img = cap.read()  # Leer imagen de la cámara

    if not success:
        break  # Si no se puede leer la imagen, salir del bucle

    # Copiar el fondo original para esta iteración
    if custom_background:
        if rightfingers == [0, 0, 0, 0, 0] and leftfingers == [0, 0, 0, 0, 0]:
            imgBG = cv2.imread('Resources/image_listos.png')
            winner = " "
            current_frame = 0
            custom_background = False  # Variable para controlar si se debe usar un fondo personalizado
        elif winner == "Derecha":
            imgBG = cv2.imread('Resources/image_right_win.png')
        elif winner == "Izquierda":
            imgBG = cv2.imread('Resources/image_left_win.png')
    else:
        imgBG = imgBG_original.copy()

    # Cambiar el tamaño de la imagen de la cámara
    cam_width = 640  # Ancho deseado para la imagen de la cámara
    cam_height = 360  # Alto deseado para que no esté tan alta

    imgScaled = cv2.resize(img, (cam_width, cam_height))

    # Posicionar la cámara en la parte inferior del fondo
    margin_bottom = 25
    top_left_x = (width - cam_width) // 2  # Centrado horizontalmente
    top_left_y = height - cam_height - margin_bottom  # Añadir margen en la parte inferior

    bottom_right_y = top_left_y + imgScaled.shape[0]
    bottom_right_x = top_left_x + imgScaled.shape[1]

    # Detectar manos
    hands, img = detector.findHands(imgScaled)
    if hands:
        if not hands_inizializado:
            if len(hands) > 1:
                rightHand_center = hands[0]['center'] if hands[0]['center'][0] > hands[1]['center'][0] else hands[1]['center']
                leftHand_center = hands[1]['center'] if hands[0]['center'][0] > hands[1]['center'][0] else hands[0]['center']    
                hands_inizializado = True        
        else:
            if len(hands) > 1:
                rightfingers = detector.fingersUp(hands[0] if hands[0]['center'] == rightHand_center else hands[1])  
                leftfingers = detector.fingersUp(hands[1] if hands[1]['center'] == leftHand_center else hands[0])  
                print("Right fingers: ", rightfingers)
                print("Left fingers: ", leftfingers)
                    
                if not gif_finished:
                        gif_launched = True  # Marcar que el GIF fue lanzado
                        print("¡GIF lanzado!")

    # Si el GIF fue lanzado, actualizar los frames
    if gif_launched:
        imgBG = lanzar_gif(imgBG)
    

    if should_shoot:
        shoot(rightfingers, leftfingers)
    

    # Colocar la imagen de la cámara escalada en el fondo
    imgBG[top_left_y:bottom_right_y, top_left_x:bottom_right_x] = imgScaled

    # Mostrar las imágenes
    cv2.imshow('image1', imgBG)

    # Salir del bucle si se presiona la tecla 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Liberar recursos
cap.release()
cv2.destroyAllWindows()
