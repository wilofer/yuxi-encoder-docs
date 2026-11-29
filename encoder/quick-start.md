---
description: "The essentials on one page: pinout, wiring rules, reading code and key numbers."
icon: bolt-lightning
---

# Quick start

Already have a finished encoder? This page has everything you need to connect it and read it. For building one, start with the [Bill of materials](bill-of-materials.md).

## 1. Pinout

The encoder ends in a three-pin XH plug.

<figure><img src=".gitbook/assets/asm_mcu_pinout.png" alt="Encoder VCC, OUT and GND wired to the 3.3 V, ADC and GND pins of a microcontroller"><figcaption><p>The numbers refer to the rules in step 2.</p></figcaption></figure>

| Wire | XH pin | Connect to |
| --- | :---: | --- |
| <mark style="color:red;">**VCC**</mark> (red) | 1 | **3.3 V** |
| <mark style="color:orange;">**OUT**</mark> (yellow) | 2 | an **analog input** (ADC pin) |
| **GND** (black) | 3 | **GND** |

## 2. Wiring rules

1. **3.3 V only**, from the same rail the ADC uses as its reference. OUT goes from 0 V up to the supply voltage.
2. **One analog pin per encoder.** Two encoders (X and Y) need two ADC channels.
3. **Common ground** with the microcontroller.
4. **Read every encoder at least every 1 ms.** That tracks wheel speeds up to 15 000 rpm.

{% hint style="warning" %}
Check the pin order on the controller side: pin 1 VCC, pin 2 OUT, pin 3 GND. Swapping VCC and GND can destroy the sensor.
{% endhint %}

More detail, including a tip for 5 V boards, is in [Connecting to a microcontroller](use/connecting.md).

## 3. Read it from a microcontroller

Read OUT, take the difference from the previous reading, correct for the wrap-around, and add up the distance. One wheel turn is two magnet turns, so a wheel of diameter *D* moves **π · D / 8192** per count.

{% tabs %}
{% tab title="MicroPython" %}
```python
from machine import ADC, Pin
import math

adc = ADC(Pin(27))            # OUT -> GP27 (ADC1) on an RP2040/RP2350 board
WHEEL_D_MM = 50.0             # your wheel diameter
MM_PER_COUNT = math.pi * WHEEL_D_MM / 8192   # 2 magnet turns per wheel turn

last = adc.read_u16() >> 4    # 12-bit reading, 0..4095
distance_mm = 0.0

while True:
    now = adc.read_u16() >> 4
    step = now - last
    if step > 2048:           # wrapped 0 -> 4095 (moving backwards)
        step -= 4096
    elif step < -2048:        # wrapped 4095 -> 0 (moving forwards)
        step += 4096
    distance_mm += step * MM_PER_COUNT
    last = now
```
{% endtab %}

{% tab title="Arduino / C++" %}
```cpp
const int   PIN_OUT     = A1;
const float WHEEL_D_MM  = 50.0f;
const float MM_PER_COUNT = PI * WHEEL_D_MM / 8192.0f;   // 2 magnet turns per wheel turn

int   last;
float distance_mm = 0;

void setup() {
  analogReadResolution(12);       // 0..4095
  last = analogRead(PIN_OUT);
}

void loop() {
  int now  = analogRead(PIN_OUT);
  int step = now - last;
  if (step >  2048) step -= 4096;   // wrap backwards
  if (step < -2048) step += 4096;   // wrap forwards
  distance_mm += step * MM_PER_COUNT;
  last = now;
}
```
{% endtab %}
{% endtabs %}

{% hint style="info" %}
This loop is the shortest possible version. For timer-based reading, direction, noise, calibration and notes for specific boards, see [Reading the encoder](use/reading.md).
{% endhint %}

## 4. Key numbers

| | |
| --- | --- |
| Supply | 3.3 V, about 6.5 mA |
| Output | analog, 0 V … VCC, ratiometric |
| Resolution | 4096 steps per magnet turn = **8192 counts per wheel turn** |
| Max wheel speed | **15 / T rpm** (T = time between readings in s); 15 000 rpm at 1 ms |
| Axle | Ø6 mm |

Full tables are in [Specifications](specifications.md). For a complete robot setup, see [Application examples](applications.md).
