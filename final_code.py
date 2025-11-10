import cv2 as cv
import numpy as np
import RPi.GPIO as GPIO
import time

# --- GPIO SETUP ---
LED1 = 17       # LED 1 pin
LED2 = 27       # LED 2 pin
ENA = 5         # L298N ENA (enable pin)
IN1 = 6         # L298N IN1
IN2 = 13        # L298N IN2

GPIO.setmode(GPIO.BCM)
GPIO.setup(LED1, GPIO.OUT)
GPIO.setup(LED2, GPIO.OUT)
GPIO.setup(ENA, GPIO.OUT)
GPIO.setup(IN1, GPIO.OUT)
GPIO.setup(IN2, GPIO.OUT)

# Create PWM for motor speed control
pwm_motor = GPIO.PWM(ENA, 1000)  # 1 kHz frequency
pwm_motor.start(0)

# --- CAMERA SETUP ---
webCam = cv.VideoCapture(0)

# Blue color range (HSV)
lower_blue = np.array([100, 150, 50])
upper_blue = np.array([140, 255, 255])

print("System ready. Press ESC to stop.")

while True:
    ret, frame = webCam.read()
    if not ret:
        print("Failed to grab frame")
        break

    frame = cv.flip(frame, 1)
    hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)
    mask = cv.inRange(hsv, lower_blue, upper_blue)
    contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

    if len(contours) > 0:
        print("Blue detected → LEDs and motor ON")
        # Turn ON LEDs
        GPIO.output(LED1, GPIO.HIGH)
        GPIO.output(LED2, GPIO.HIGH)
        # Run motor forward
        GPIO.output(IN1, GPIO.HIGH)
        GPIO.output(IN2, GPIO.LOW)
        pwm_motor.ChangeDutyCycle(80)  # speed 0–100%
    else:
        print("No blue → OFF")
        GPIO.output(LED1, GPIO.LOW)
        GPIO.output(LED2, GPIO.LOW)
        GPIO.output(IN1, GPIO.LOW)
        GPIO.output(IN2, GPIO.LOW)
        pwm_motor.ChangeDutyCycle(0)

    # Show camera view
    cv.imshow("Camera", frame)
    cv.imshow("Mask", mask)

    # Exit on ESC
    if cv.waitKey(1) == 27:
        break

# --- CLEANUP ---
webCam.release()
cv.destroyAllWindows()
pwm_motor.stop()
GPIO.cleanup()
