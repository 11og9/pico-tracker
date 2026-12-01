# Steps + temperature/humidity + GPS on a Pico 2 W
# Sends readings over USB and Bluetooth (shows up as "PicoTracker")
# Accelerometer: SDA -> GP4, SCL -> GP5
# DHT11:         DATA -> GP15
# GPS:           GPS TX -> GP1, GPS RX -> GP0
from machine import Pin, I2C, UART
import dht, math, struct, time, bluetooth

# --- Sensors ---
accel = I2C(0, sda=Pin(4), scl=Pin(5))
accel.writeto_mem(0x1D, 0x2A, b"\x01")       # turn the accelerometer on
sensor = dht.DHT11(Pin(15))
gps = UART(0, 4800, tx=Pin(0), rx=Pin(1), timeout=100)   # EM-406A talks at 4800

# --- Bluetooth ---
ble = bluetooth.BLE()
ble.active(True)
SERVICE = bluetooth.UUID("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
CHANNEL = bluetooth.UUID("6E400003-B5A3-F393-E0A9-E50E24DCCA9E")
((channel,),) = ble.gatts_register_services([(SERVICE, [(CHANNEL, bluetooth.FLAG_NOTIFY)])])
computer = None                              # who is connected (None = nobody)

def advertise():
    ble.gap_advertise(100_000, b"\x02\x01\x06\x0c\x09PicoTracker")   # "I'm PicoTracker"

def on_bluetooth(event, data):
    global computer
    if event == 1:                           # connected
        computer = data[0]
    if event == 2:                           # disconnected
        computer = None
        advertise()

ble.irq(on_bluetooth)
advertise()

def send(text):
    print(text)                              # USB
    if computer is not None:                 # Bluetooth, 20 letters at a time
        data = (text + "\n").encode()
        try:
            for i in range(0, len(data), 20):
                ble.gatts_notify(computer, channel, data[i:i+20])
        except OSError:
            pass

# --- Starting values ---
steps = 0
stepping = False
weather = "waiting for sensor"
gps_time = "--"
satellites = "0"
location = "no fix yet"
count = 0

while True:
    # 1. Steps
    x, y, z = struct.unpack(">hhh", accel.readfrom_mem(0x1D, 0x01, 6))
    total = math.sqrt(x*x + y*y + z*z) / 16384   # in g (still = about 1)
    if total > 1.2 and not stepping:         # a jolt = one step
        steps = steps + 1
        stepping = True
    if total < 1.05:                         # jolt over, ready for the next
        stepping = False

    # 2. GPS
    if gps.any():
        try:
            p = gps.readline().decode().split(",")
            if "GGA" in p[0]:
                gps_time = p[1][0:2] + ":" + p[1][2:4] + ":" + p[1][4:6] + " UTC"
                satellites = p[7]
                if p[6] == "0":
                    location = "no fix yet"
                else:
                    location = p[2] + p[3] + " " + p[4] + p[5]
        except:
            pass                             # half a line - skip it

    count = count + 1

    # 3. Every 2 s: temp/humidity (the DHT11 is slow)
    if count % 100 == 0:
        try:
            sensor.measure()
            weather = str(sensor.temperature()) + " C, " + str(sensor.humidity()) + " %"
        except:
            weather = "temp sensor not responding"

    # 4. Every 0.5 s: send everything
    if count % 25 == 0:
        send("Steps: " + str(steps) + " | " + weather)
        send("GPS: " + gps_time + " | satellites: " + satellites + " | " + location)

    time.sleep(0.02)                         # 50 times a second
