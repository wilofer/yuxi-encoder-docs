---
description: "Where the encoder is used: odometry pods, X/Y layout on a robot, wiring and reading the signal."
icon: robot
---

# Application examples

## Odometry pod

The encoder's main job is the **YUXI Odometry pod**. The pod holds a free-running wheel on a 6 mm axle, and the axle passes through the encoder's 24-tooth gear. The encoder housing sits in the pod body on a pivot at one corner. A 5 × 50 mm extension spring keeps the wheel pressed to the floor.

<figure><img src=".gitbook/assets/app_pod.png" alt="Encoder installed in the YUXI odometry pod"><figcaption><p>Encoder in the pod, as placed in the hardware repository's "Odometry pod assembly" model.</p></figcaption></figure>

## Two pods on a robot

A robot uses two pods mounted at **right angles**: one wheel rolls along the robot's X axis, the other along Y. Together with the heading from an IMU, the two distances give the robot's position on the field.

{% columns %}
{% column width="55%" %}
<figure><img src=".gitbook/assets/app_robot_layout.png" alt="Robot top view with X and Y pods"><figcaption><p>Typical layout, top view.</p></figcaption></figure>
{% endcolumn %}

{% column width="45%" %}
**Mounting tips**

* Place the two pods along **perpendicular axes**.
* Adjust their height so both wheels have **good, consistent contact** with the field.
* Keep the cables away from moving mechanisms, and give them some strain relief near the XH plug.
{% endcolumn %}
{% endcolumns %}

## Wiring to the Pinpoint computer

In the YUXI Odometry set, both encoders plug into the **Pinpoint computer**. Encoder X and encoder Y each go to one of its analog inputs, and both share its 3.3 V and GND. The Pinpoint computer counts the encoder signals, combines them with its IMU, and reports X, Y and heading to the robot controller over I²C.

<figure><img src=".gitbook/assets/app_wiring.png" alt="Two encoders wired to the Pinpoint computer"><figcaption><p>Two encoders on one Pinpoint computer.</p></figcaption></figure>

{% hint style="warning" %}
**3.3 V only.** Power the encoder from the same 3.3 V rail as the ADC that reads it. The output is ratiometric, so a shared rail keeps the reading independent of supply variations.
{% endhint %}

## Reading it with your own microcontroller

Any microcontroller with a 12-bit ADC can use the encoder directly. Wire it as shown in [Electronics → Connecting to a microcontroller](assembly/electronics.md#connecting-to-a-microcontroller). Read OUT often enough, take the difference from the previous reading, correct for the wrap-around, and convert to distance. One wheel turn is two magnet turns, so a wheel of diameter *D* moves **π · D / 8192** per count.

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
**Read fast enough.** The wrap correction works as long as the magnet turns less than half a revolution between two readings. That is a quarter turn of the wheel. Reading every 1 ms allows more than 15 000 wheel rpm — see [Specifications](specifications.md#maximum-speed-without-skipping).
{% endhint %}

## Other uses

Anything that turns a 6 mm shaft can be measured the same way:

* **Arm or turret joints** — absolute angle within one magnet turn, plus turn counting.
* **Wheel or roller speed** — differentiate the distance over time.
* **Manual input knobs** — a smooth, contactless "infinite" knob.
