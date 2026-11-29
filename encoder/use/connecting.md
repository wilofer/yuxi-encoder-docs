---
description: "Pinout, the wiring rules to follow, and practical notes for connecting the encoder to any microcontroller."
icon: plug
---

# Connecting to a microcontroller

The finished encoder has a three-pin XH plug. It works with any microcontroller that has an analog input (ADC). No library or configuration is needed, because the sensor's output is a plain voltage.

<figure><img src="../.gitbook/assets/asm_mcu_pinout.png" alt="Encoder VCC, OUT and GND wired to the 3.3 V, ADC and GND pins of a microcontroller"><figcaption><p>General pinout. The numbers refer to the rules below.</p></figcaption></figure>

| Wire | XH pin | Connect to |
| --- | :---: | --- |
| <mark style="color:red;">**VCC**</mark> (red) | 1 | **3.3 V** pin of the microcontroller |
| <mark style="color:orange;">**OUT**</mark> (yellow) | 2 | an **analog input** (ADC pin) |
| **GND** (black) | 3 | **GND** |

## Rules to follow

{% stepper %}
{% step %}
#### 3.3 V only, from the ADC's own rail

The encoder is built and specified for **3.3 V**. OUT swings from 0 V up to the supply voltage, so the supply must never be higher than what the ADC pin accepts.

The output is **ratiometric**: the voltage is a fixed fraction of the supply. Take VCC from the same rail the ADC uses as its reference, so supply ripple or sag cancels out instead of showing up as a change in angle.
{% endstep %}

{% step %}
#### An analog pin, one per encoder

OUT is an analog voltage, and a digital input only sees 0 or 1. Use an **ADC-capable pin**. Two encoders (X and Y) need **two** ADC channels.
{% endstep %}

{% step %}
#### Common ground

Encoder **GND** and microcontroller **GND** must be connected. Without a shared ground the ADC reading is meaningless.
{% endstep %}

{% step %}
#### Read every encoder at least every 1 ms

Between two readings the magnet must turn **less than half a turn**. Otherwise the controller can't tell which way the output wrapped, and counts are lost. The highest wheel speed that is still tracked is **15 / T rpm** (T = time between readings in seconds). At 1 ms that is 15 000 rpm. How to read reliably is explained in [Reading the encoder](reading.md).
{% endstep %}
{% endstepper %}

{% hint style="danger" %}
**Match the plug.** The male header on the controller side must have the same order: pin 1 VCC, pin 2 OUT, pin 3 GND. Swapping VCC and GND can destroy the sensor. Check the order with a multimeter before you plug in for the first time.
{% endhint %}

## Practical notes

{% columns %}
{% column %}
**Electrical**

* **ADC resolution.** A 12-bit ADC gives the full **8192 counts per wheel turn**. A 10-bit ADC works too, but gives 2048 counts per wheel turn.
* **Supply current** is about 6.5 mA per encoder, so two encoders can share any 3.3 V pin.
* **Leave the other pads free.** SCL, SDA and GPO stay unconnected, and DIR stays tied to GND.
* **Several encoders** share the 3.3 V and GND wires. Each needs its own ADC pin.
{% endcolumn %}

{% column %}
**Cable**

* **Keep it short.** 10–30 cm is plenty in a robot; longer cables pick up more noise.
* **Route it away from motor and servo wires.** OUT is an analog signal. Lightly twisting the three wires together helps.
* **Give it strain relief** near the XH plug, so robot vibration doesn't work the crimps loose.
* On the controller side, use a **3-pin XH male header** with the same pin order.
{% endcolumn %}
{% endcolumns %}

{% hint style="info" %}
**5 V boards such as the Arduino Uno:** power the encoder from the board's **3.3 V** pin, connect that 3.3 V to **AREF**, and call `analogReference(EXTERNAL)` before the first `analogRead()`. Then the ADC's full range matches the encoder's 0–3.3 V. Don't connect anything to AREF without that call.
{% endhint %}

For the complete YUXI Odometry setup with two encoders on the Pinpoint computer, see [Application examples](../applications.md#wiring-to-the-pinpoint-computer).
