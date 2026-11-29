---
description: "Prepare the AS5600 breakout: remove R4, tie DIR to GND and solder the three signal wires."
icon: bolt
---

# Electronics

Three short soldering steps turn a stock AS5600 breakout into the encoder's sensor board. You only use three pads: **VCC**, **OUT** and **GND**.

{% hint style="info" %}
**Order of work: solder → fix → crimp.** The XH housing is about 9.8 × 5.7 mm. The window in the floor of the lower part is 12.6 × 5.8 mm, which leaves almost no clearance on a printed part. So on this page you only solder **bare wires**. The connector goes on in [mechanical step M3](mechanical.md), after the board is screwed into the housing.
{% endhint %}

{% hint style="warning" %}
**Pad order differs between suppliers.** The drawings use the most common layout: DIR · SCL · SDA · GPO along one edge, VCC · OUT · GND along the opposite edge. Always follow the labels printed on your board.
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

<figure><img src="../.gitbook/assets/asm_e2_dir_gnd.png" alt="Thin wire jumper from DIR to GND routed around the chip on the top side"><figcaption></figcaption></figure>

Solder a piece of **thin wire** from the **DIR** pad to the **GND** pad on the **top (component) side**. The two pads sit on opposite edges. Route the wire around the chip as shown, never across it, and press it flat against the board.

{% hint style="warning" %}
**The wire must stay lower than the AS5600 chip in the centre.** The magnet gear spins about 2 mm above the chip. Anything taller than the chip can rub against the gear or push the magnet out of its air gap. Keep the solder joints low, too.
{% endhint %}

With DIR on GND, the output value rises when the magnet turns clockwise. DIR must never be left floating.

<details>

<summary>Reserve option: the jumper on the bottom side</summary>

<figure><img src="../.gitbook/assets/asm_e2_dir_gnd_bottom.png" alt="Wire jumper from DIR to GND across the bottom side"><figcaption></figcaption></figure>

If the top side doesn't work for your board, run the jumper across the bottom side instead. On the bottom it lies where the board is mounted in the housing and shares the space with the three signal wires, so it is only the second choice. Keep it as flat as possible so the board still sits level in its pocket.

</details>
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

## Next

Once the housing is assembled, wire the encoder to your controller: [Connecting to a microcontroller](../use/connecting.md) has the pinout and the rules to follow, and [Reading the encoder](../use/reading.md) shows how to turn the signal into distance.
