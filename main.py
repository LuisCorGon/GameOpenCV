import cv2
import cvzone

cap = cv2.VideoCapture(0)

def changeBackground(img, imgBG):
    return 0


while True:
    imgBG = cv2.imread('Resources/image1.png')

    
    succes, img = cap.read()
    cv2.imshow('img', img)
    cv2.imshow('image1', imgBG)

    cv2.waitKey(1)