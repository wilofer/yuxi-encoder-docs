---
description: "Prepare the AS5600 breakout: remove R4, tie DIR to GND, solder the three signal wires and fit the XH connector."
icon: bolt
---

# Electronics

Four short soldering steps turn a stock AS5600 breakout into the encoder's sensor board. You only use three pads: **VCC**, **OUT** and **GND**.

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
{% endstep %}

{% step %}
### E4 — Fit the XH connector

<figure><img src="../.gitbook/assets/asm_e4_connector.png" alt="XH 3-pin housing with wires, heat-shrink and mating header"><figcaption></figcaption></figure>

Slide a piece of heat-shrink over the three wires first. Then crimp the XH contacts onto the free ends and push them into the 3-pin **female housing** in the order **VCC – OUT – GND** (seen from the top of the connector). Shrink the tubing over the bundle next to the housing.

The matching **male header** sits on the controller side (for example, the Pinpoint computer).
{% endstep %}

{% step %}
### E5 — Check with a multimeter

Before connecting anything:

* **Continuity:** each pad on the board → its pin in the connector (VCC → pin 1, OUT → pin 2, GND → pin 3).
* **No shorts:** VCC ↔ GND and OUT ↔ GND must **not** beep.
* **DIR:** DIR ↔ GND beeps.
{% endstep %}
{% endstepper %}

{% hint style="success" %}
The board is ready. Continue with the [Mechanical](mechanical.md) assembly — the wires go through the floor of the lower part in step M2.
{% endhint %}
