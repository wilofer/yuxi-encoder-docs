---
description: "Turn the analog output into distance: sampling, wrap-around, direction, noise, calibration, with MicroPython and Arduino code."
icon: code
---

# Reading the encoder

The encoder outputs the **angle of the magnet** as a voltage: 0 V at 0°, rising to VCC just before 360°, then jumping back to 0 V. Your program turns that sawtooth into travelled distance in four steps:

1. Read OUT at a **fixed rate**, at least every 1 ms.
2. Take the **difference** from the previous reading.
3. **Correct the wrap-around**: if the difference is larger than half a turn, the output jumped.
4. Add the differences up in an integer **counter** and convert to millimetres when you need it.

One wheel turn is two magnet turns, so a wheel of diameter *D* moves **π · D / 8192** per count.

## Example code

Both examples read one encoder 1000 times per second from a timer, so the reading rate doesn't depend on what the rest of your program is doing.

{% tabs %}
{% tab title="MicroPython" %}
```python
from machine import ADC, Pin, Timer
import math

WHEEL_D_MM   = 50.0         # your wheel diameter (calibrate, see below)
DIRECTION    = 1            # set to -1 if driving forward counts down
MM_PER_COUNT = math.pi * WHEEL_D_MM / 8192   # 2 magnet turns per wheel turn

adc = ADC(Pin(27))          # OUT -> GP27 (ADC1) on an RP2040/RP2350 board

def read12():
    return adc.read_u16() >> 4          # 12-bit value, 0..4095

last   = read12()           # first reading = zero point
counts = 0                  # wheel counts since start (integer, no drift)

def update(_):
    global last, counts
    now  = read12()
    step = now - last
    if step > 2048:         # jumped 0 -> 4095: moving backwards
        step -= 4096
    elif step < -2048:      # jumped 4095 -> 0: moving forwards
        step += 4096
    counts += step
    last = now

Timer(freq=1000, mode=Timer.PERIODIC, callback=update)   # read every 1 ms

def distance_mm():
    return DIRECTION * counts * MM_PER_COUNT
```
{% endtab %}

{% tab title="Arduino / C++" %}
```cpp
const int   PIN_OUT      = A1;
const float WHEEL_D_MM   = 50.0f;   // your wheel diameter (calibrate, see below)
const int   DIRECTION    = 1;       // set to -1 if driving forward counts down
const float MM_PER_COUNT = PI * WHEEL_D_MM / 8192.0f;   // 2 magnet turns per wheel turn
const unsigned long PERIOD_US = 1000;                   // read every 1 ms

int  last;
long counts = 0;                    // wheel counts since start (integer, no drift)
unsigned long nextRead;

void setup() {
  analogReadResolution(12);         // 12-bit boards (RP2040, SAMD, ESP32 ...); 10-bit boards: see below
  last = analogRead(PIN_OUT);       // first reading = zero point
  nextRead = micros();
}

void loop() {
  if ((long)(micros() - nextRead) >= 0) {
    nextRead += PERIOD_US;
    int now  = analogRead(PIN_OUT);
    int step = now - last;
    if (step >  2048) step -= 4096; // jumped 0 -> 4095: moving backwards
    if (step < -2048) step += 4096; // jumped 4095 -> 0: moving forwards
    counts += step;
    last = now;
  }
  // ... the rest of your program. Never block here for more than about 1 ms.
}

float distanceMm() { return DIRECTION * counts * MM_PER_COUNT; }
```
{% endtab %}
{% endtabs %}

## Things to get right

<details>

<summary><strong>Read at a steady rate, fast enough</strong></summary>

The wrap correction only works if the magnet turns **less than half a turn** between two readings, which is a quarter turn of the wheel. The highest wheel speed you can follow is **15 / T rpm**, with T the time between readings in seconds:

| Reading every | Max. wheel speed |
| --- | --- |
| 10 ms | 1 500 rpm |
| 2 ms | 7 500 rpm |
| 1 ms | 15 000 rpm |

Read from a **timer**, not from a main loop whose speed changes with the rest of your code. A single long pause (a blocking `delay()`, a slow display update, garbage collection) can be enough to lose counts during a fast move.

</details>

<details>

<summary><strong>Start from zero, keep an integer counter</strong></summary>

The output is an absolute angle **within one magnet turn**. It says nothing about how far the robot has already driven, and the encoder doesn't remember anything when the power goes off. Take the first reading after start-up as the zero point.

Accumulate in an **integer** counter (32-bit is enough for about 40 km on a 50 mm wheel) and only convert to millimetres when you need the value. Adding small floating-point steps thousands of times per second slowly loses precision.

</details>

<details>

<summary><strong>Set the direction once</strong></summary>

With DIR tied to GND, the output rises when the magnet turns clockwise (seen from the magnet). The gear pair turns the magnet **the opposite way** to the wheel, and the sign also depends on which way round the pod is mounted. Don't work it out on paper: push the robot forward by hand, and if the distance goes down, set `DIRECTION = -1`.

</details>

<details>

<summary><strong>Noise: average after unwrapping, never before</strong></summary>

A 12-bit ADC reading jitters by a few counts even when the wheel is still. If you want to smooth it, take several quick ADC samples and average them. Average the **corrected steps**, or the samples relative to the last value, but **never the raw values**: near the wrap point, averaging 4090 and 5 gives about 2048, which is half a turn off.

Keep the extra samples inside your 1 ms budget. For odometry, the jitter mostly cancels out in the accumulated distance anyway.

</details>

<details>

<summary><strong>Calibrate the wheel diameter</strong></summary>

The nominal diameter is never exact: tread compression and the spring pressure change the effective rolling diameter. Push the robot along a measured straight line, at least 2 m long, and compare:

$$D_\text{new} = D_\text{old} \cdot \frac{\text{measured distance}}{\text{distance from the encoder}}$$

Repeat a few times and use the average.

</details>

<details>

<summary><strong>Two encoders and ADC channel switching</strong></summary>

Read the X and Y encoders **in the same timer tick**, one right after the other, so both distances belong to the same moment.

On many microcontrollers one ADC is switched between channels. The first sample after switching can be slightly off while the ADC's sampling capacitor settles. If you see a fixed offset or extra noise only when reading two channels, take a dummy read after switching, or read each channel twice and keep the second value.

</details>

<details>

<summary><strong>Microcontroller-specific notes</strong></summary>

* **10-bit boards (Arduino Uno and other AVR boards):** leave out `analogReadResolution()`, and use **1024 / 512** instead of 4096 / 2048 in the wrap correction. One wheel turn is then **2048 counts**, so use π · D / 2048 per count. One `analogRead()` takes about 0.1 ms, so 1 kHz is still easy.
* **ESP32:** its ADC is noticeably non-linear near both ends of the range. That shows up as a small angle error once per magnet turn. Use calibrated readings (`analogReadMilliVolts()`) or another board if that matters.
* **RP2040 / RP2350:** the 12-bit ADC is read as a 16-bit value in MicroPython (`read_u16()`), so shift right by 4.

</details>

<details>

<summary><strong>Small effects you can usually ignore</strong></summary>

* **Wrap-point compression.** The output can't reach exactly 0 V or exactly VCC, so the last few counts before the wrap are squeezed together. The error is limited to that small region and doesn't add up over many turns. If you need it, record the lowest and highest raw values over a few slow turns and rescale them to 0…4095.
* **Filter delay.** The AS5600's internal filter needs about 2.2 ms to settle, so the reading lags the real position by roughly that much during fast moves. The distance isn't lost, it just arrives a moment later.
* **Gear backlash.** When the wheel reverses, the printed gears have a little play. For example, 0.1 mm of play at the teeth is about 0.5° of wheel rotation, or about 0.2 mm on a 50 mm wheel, per direction change.

</details>

In the YUXI Odometry set, the Pinpoint computer does all of this for you. See [Application examples](../applications.md).
