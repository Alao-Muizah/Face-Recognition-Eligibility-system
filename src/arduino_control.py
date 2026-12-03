import time
import serial

arduino = None

# Trying to connect to the Arduino
try:
    arduino = serial.Serial(
        port='COM3',
        baudrate=9600,
        timeout=1
    )

    time.sleep(2)
    print("Arduino connected successfully.")

except (serial.SerialException, OSError):
    print("Arduino not connected. Proceeding without hardware indicators...")

print("Arduino module loaded successfully.")
       
def arduino_open():
    return arduino is not None and arduino.is_open


def green_light():
    if arduino_open():
        arduino.write(b'G')


def red_light():
    if arduino_open():
        arduino.write(b'R')


def light_off():
    if arduino_open():
        arduino.write(b'O')
        
        