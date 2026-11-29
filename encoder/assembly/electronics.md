---
description: "Prepare the AS5600 breakout (remove R4, tie DIR to GND, solder three wires) and wire the encoder to a microcontroller."
icon: bolt
---

# Electronics

Three short soldering steps turn a stock AS5600 breakout into the encoder's sensor board. You only use three pads: **VCC**, **OUT** and **GND**.

{% hint style="info" %}
**Order of work: solder → fix → crimp.** The XH housing is about 9.8 × 5.7 mm. The window in the floor of the lower part is 12.6 × 5.8 mm, which leaves almost no clearance on a printed part. So on this page you only solder **bare wires**. The connector goes on in [mechanical step M3](mechanical.md), after the board is screwed into the housing.
{% endhint %}

{% hint style="warning" %}
**Pad order differs between suppliers.** The drawings use the most common layout (VCC · OUT · GND · DIR on one side). Always follow the labels printed on your board.
{% endhint %}

{% stepper %}
{% step %}
### E1 — Remove resistor R4

<figure><img src="../.gitbook/assets/asm_e1_remove_r4.png" alt="Removing resistor R4 from the AS5600 breakout"><figcaption></figcaption></figure>

Find the small 0805 resistor marked **R4** on the silkscreen. Heat both ends with the soldering iron and lift it off.

On these modules R4 holds the GPO pin low, which interferes with the analog output. Without it, OUT behaves as a clean analog angle output.
{% endstep %}

{% step %}
### E2 — Tie DIR to GND

<figure><img src="../.gitbook/assets/asm_e2_dir_gnd.png" alt="Short jumper wire from DIR to GND on the bottom side"><figcaption></figcaption></figure>

Solder a short piece of wire from the **DIR** pad to the **GND** pad. Do it on the **bottom** side of the board (the side without components), so nothing sticks up towards the magnet gear.

With DIR on GND, the output value rises when the magnet turns clockwise. DIR must never be left floating.
{% endstep %}

{% step %}
### E3 — Solder the three signal wires

<figure><img src="../.gitbook/assets/asm_e3_wires.png" alt="Three wires soldered to VCC, OUT and GND on the bottom side"><figcaption></figcaption></figure>

Cut three wires of **equal length, 10–30 cm**. Red for **VCC**, yellow for **OUT**, black for **GND** is a good convention. Solder them to the pads on the **bottom side**:

* Keep the solder joints **as close to the board as possible**.
* Bend the wires so they point **towards the centre of the board**. In the housing they go straight down through the window in the floor.
* Leave the free ends **bare**. Don't fit the XH connector yet.

If you use pre-crimped XH leads, solder their bare ends to the board. The small contacts pass through the window; only the plastic housing doesn't.
{% endstep %}
{% endstepper %}

{% hint style="success" %}
The board is ready. Continue with the [Mechanical](mechanical.md) assembly: the wires go through the floor of the lower part in step **M2**, and get their connector in step **M3**.
{% endhint %}

## Connecting to a microcontroller

The finished encoder has a three-pin XH plug. It works with any microcontroller that has an analog input (ADC).

<figure><img src="../.gitbook/assets/asm_mcu_pinout.png" alt="Encoder VCC, OUT and GND wired to the 3.3 V, ADC and GND pins of a microcontroller"><figcaption><p>General pinout. The numbers refer to the rules below.</p></figcaption></figure>

| Wire | XH pin | Connect to |
| --- | :---: | --- |
| <mark style="color:red;">**VCC**</mark> (red) | 1 | **3.3 V** pin of the microcontroller |
| <mark style="color:orange;">**OUT**</mark> (yellow) | 2 | an **analog input** (ADC pin) |
| **GND** (black) | 3 | **GND** |

### Rules to follow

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

Between two readings the magnet must turn **less than half a turn**. Otherwise the controller can't tell which way the output wrapped, and counts are lost. The highest wheel speed that is still tracked is **15 / T rpm** (T = time between readings in seconds). At 1 ms that is 15 000 rpm. See [Specifications](../specifications.md#maximum-speed-without-skipping).
{% endstep %}
{% endstepper %}

Also keep in mind:

* **ADC resolution.** A 12-bit ADC gives the full **8192 counts per wheel turn**. A 10-bit ADC works too, but gives 2048 counts per wheel turn.
* **Leave the other pads free.** SCL, SDA and GPO stay unconnected, and DIR stays tied to GND (step E2).
* **Match the plug.** The male header on the controller side must have the same order: pin 1 VCC, pin 2 OUT, pin 3 GND. Swapping VCC and GND can destroy the sensor.
* **Route the cable away from motor and servo wires.** OUT is an analog signal and picks up noise.

{% hint style="info" %}
**5 V boards such as the Arduino Uno:** power the encoder from the board's **3.3 V** pin, connect that 3.3 V to **AREF**, and call `analogReference(EXTERNAL)` before the first `analogRead()`. Then the ADC's full range matches the encoder's 0–3.3 V. Don't connect anything to AREF without that call.
{% endhint %}

For the Pinpoint computer setup and example code, see [Application examples](../applications.md).
