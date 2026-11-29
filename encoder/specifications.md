---
description: "Electrical and mechanical characteristics of the YUXI Encoder, its dimensions and its maximum speed."
icon: ruler-combined
---

# Specifications

## Electrical

| Parameter | Value |
| --- | --- |
| Sensor | ams / Infineon AS5600 on a breakout module |
| Supply voltage | 3.3 V |
| Supply current | ≈ 6.5 mA (AS5600 typical, normal mode) |
| Output | Analog, 0 V … VDD, ratiometric to the supply |
| Sensor resolution | 12 bit — 4096 positions per magnet turn |
| Encoder resolution | **8192 counts per wheel turn** (≈ 0.044° of the wheel) |
| Distance per count | π · D / 8192 (D = wheel diameter; ≈ 0.019 mm for a 50 mm wheel) |
| Internal sampling | every 150 µs |
| Output settling (default filter) | 2.2 ms |
| Direction | DIR tied to GND — value rises with clockwise magnet rotation |
| Connector | XH 2.5 mm, 3-pin: VCC · OUT · GND |
| Cable | 3 wires, 10–30 cm |

## Mechanical

| Parameter | Value |
| --- | --- |
| Housing size | 45.1 × 38.65 × 24.8 mm |
| Overall length with gear | 50.6 mm |
| Wheel axle | Ø6 mm, through the 24-tooth gear |
| Bearings | 3 × MR106ZZ (6 × 10 × 3 mm): two on the axle, one on the magnet gear |
| Gear pair | 24 : 12 (ratio 2 : 1), module 1, herringbone, 6 mm wide |
| Axle-to-sensor distance | 18.0 mm |
| Magnet | Ø4 × 2 mm, diametrically magnetised |
| Air gap (chip top → magnet) | 2.3 mm |
| Housing screws | 4 × M3 × 20 countersunk, on a 22.2 × 30.64 mm pattern |
| Board mounting | 4 × M3 × 12 button head, 16 × 16 mm pattern |
| Printed parts | 6 (lower, upper, 3 spacers, 2 gears) |
| Material | PLA, PETG or ABS |

## Dimensions

<figure><img src=".gitbook/assets/spec_dimensions.png" alt="Top, front and right views with main dimensions"><figcaption><p>Main dimensions in millimetres.</p></figcaption></figure>

## Maximum speed without skipping

The controller only sees the magnet angle *between* readings. To count correctly it must see the magnet move **less than half a turn** from one reading to the next — otherwise a forward step looks like a backward one. Because the magnet turns twice per wheel turn, that is a **quarter turn of the wheel** per reading.

<figure><img src=".gitbook/assets/spec_max_rpm.png" alt="Maximum wheel speed versus reading interval"><figcaption><p>Maximum wheel speed without skipping, against the time between two readings.</p></figcaption></figure>

$$
n_\text{wheel, max} = \frac{1/4\ \text{turn}}{T} = \frac{15}{T}\ \text{rpm} \qquad (T \text{ in seconds})
$$

| Reading interval *T* | Max. wheel speed | 50 mm wheel |
| --- | --- | --- |
| 10 ms | 1 500 rpm | ≈ 3.9 m/s |
| 2 ms | 7 500 rpm | ≈ 19.6 m/s |
| **1 ms** (YUXI firmware updates faster than this) | **15 000 rpm** | ≈ 39 m/s |
| ≤ 150 µs (AS5600 update rate) | 100 000 rpm | — |

{% hint style="info" %}
At the YUXI firmware's update rate (faster than 1 ms), the encoder keeps counting correctly above **15 000 wheel rpm** — far beyond any robot's speed. In practice the printed gears and bearings set the limit, not the electronics.
{% endhint %}

## Downloads

<a href="https://github.com/wilofer/yuxi-odometry-hardware/tree/main/stl/pod%20v2" class="button primary" data-icon="cube">STL files</a> <a href="https://github.com/wilofer/yuxi-odometry-hardware/tree/main/step" class="button secondary" data-icon="file">STEP model</a>
