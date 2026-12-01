# Pico Tracker

A Raspberry Pi Pico 2 W that counts steps, reads temperature/humidity, and tracks GPS position. It sends the readings over **USB** and **Bluetooth** to a web page that shows them live on cards and a map.

## Parts

- Raspberry Pi Pico 2 W (MicroPython)
- SparkFun MMA8452Q accelerometer
- DHT11 temperature/humidity sensor
- EM-406A GPS module

## Wiring

| Part | Part pin | Pico pin |
|---|---|---|
| Accelerometer | 3.3V | 3V3 OUT (pin 36) |
| | SDA | GP4 (pin 6) |
| | SCL | GP5 (pin 7) |
| | GND | GND (pin 38) |
| DHT11 | VCC | 3V3 OUT (pin 36) |
| | DATA | GP15 (pin 20) |
| | GND | GND |
| EM-406A GPS | 1 – GND | GND |
| | 2 – VCC (4.5–6.5V) | VBUS (pin 40) on USB power, VSYS (pin 39) on a battery pack |
| | 3 – RX | GP0 (pin 1) |
| | 4 – TX | GP1 (pin 2) |
| | 5 – GND | GND |
| | 6 – PPS | not connected |

The GPS needs at least 4.5V, so don't power it from 3.3V.

## Running it

1. Flash MicroPython for the **Pico 2 W** onto the board.
2. Open `main.py` in Thonny and save it to the Pico as `main.py`. It now runs on its own whenever the Pico gets power.
3. Open `index.html` in **Chrome or Edge**, which can talk to USB and Bluetooth devices.
4. Connect:
   - **Connect Pico (USB):** with the Pico plugged in. Close Thonny first, because only one program can use the USB port at a time.
   - **Connect Pico (Bluetooth):** pick **PicoTracker** from the list.
   - **Demo:** simulated data, for showing the page without the device.

Every 0.5 seconds the Pico sends two lines, which you can also see in Thonny:

```
Steps: 14 | 22 C, 41 %
GPS: 16:12:29 UTC | satellites: 07 | 4220.3047N 07105.2934W
```

The GPS needs open sky to find its position. Indoors it will usually say `no fix yet`.

## How it works

- **Steps:** the accelerometer gives x, y and z acceleration. The total `sqrt(x² + y² + z²)` is about 1 g when still. A jolt above 1.2 g counts as a step, and the next step is only counted once the reading drops back below 1.05 g.
- **Temperature/humidity:** read from the DHT11 every 2 seconds (it can't go faster).
- **GPS:** the module sends text sentences over serial at 4800 baud. The program uses the `GGA` sentence, which has the time, satellite count and position (in degrees + minutes, `ddmm.mmmm`).
- **Bluetooth:** the Pico advertises as `PicoTracker` and sends each line in 20-character pieces using the Nordic UART service ID. The web page joins the pieces back into lines.
