---
description: "Build the housing: PCB nuts, board, XH connector, bearings, gears, spacers and the upper part."
icon: gears
---

# Mechanical

Eight steps with a screwdriver, a hex key and the crimp tool. In the drawings, pale parts are already in place and parts in full colour are added in that step.

{% stepper %}
{% step %}
### M1 — Square nuts for the PCB screws

<figure><img src="../.gitbook/assets/asm_m1_pcb_nuts.png" alt="Four square nuts pushed into the underside of the lower part"><figcaption></figcaption></figure>

Turn the **lower part** upside down. Push one M3 square nut fully into each of the **four square pockets** in the bottom face.

The four nuts captured during printing are already inside. These four are extra and hold the board screws.
{% endstep %}

{% step %}
### M2 — Mount the AS5600 board

<figure><img src="../.gitbook/assets/asm_m2_pcb.png" alt="AS5600 board lowered into the lower part, bare wires through the floor window"><figcaption></figcaption></figure>

1. Feed the three **bare** wires **down through the window in the floor** of the lower part.
2. Lower the board into its pocket, **chip side up**, and pull the wires gently from below.
3. Fasten it with **4 × M3 × 12 button-head screws** into the square nuts from M1. Snug, not tight.
{% endstep %}

{% step %}
### M3 — Fit the XH connector

<figure><img src="../.gitbook/assets/asm_m3_connector.png" alt="Crimp contacts on the wire ends being pushed into the XH housing below the lower part"><figcaption></figcaption></figure>

The board is now fixed, so the connector can go on the wires that come out of the floor.

1. Slide a piece of **heat-shrink** over the three wires.
2. Crimp an **XH contact** onto each wire end. Skip this if you used pre-crimped leads.
3. Push the contacts into the 3-pin **female housing** until they click: **pin 1 VCC, pin 2 OUT, pin 3 GND**.
4. Pull the heat-shrink up to the housing and shrink it.

Check with a multimeter before you close the housing. Probe the pads from the top (chip) side of the board:

* **Continuity:** each pad → its pin in the connector (VCC → 1, OUT → 2, GND → 3).
* **No shorts:** VCC ↔ GND and OUT ↔ GND must **not** beep.
* **DIR:** DIR ↔ GND beeps.
{% endstep %}

{% step %}
### M4 — Lower axle bearing and 24-tooth gear

<figure><img src="../.gitbook/assets/asm_m4_axle.png" alt="Bearing into the round seat, 24-tooth gear on top"><figcaption></figcaption></figure>

1. Press an **MR106ZZ bearing** into the round seat at the gear end of the lower part.
2. Place the **24-tooth driving gear** on top of the bearing, bore aligned with the bearing.
{% endstep %}

{% step %}
### M5 — Magnet gear and upper axle bearing

<figure><img src="../.gitbook/assets/asm_m5_gear12.png" alt="12-tooth magnet gear over the chip, upper axle bearing on the 24-tooth gear"><figcaption></figcaption></figure>

1. Place the **12-tooth magnet gear** over the chip, flat (magnet) side down, and mesh its teeth with the 24-tooth gear.
2. Put the second **MR106ZZ bearing** on top of the 24-tooth gear.
{% endstep %}

{% step %}
### M6 — Place the spacers

<figure><img src="../.gitbook/assets/asm_m6_spacers.png" alt="Spacer 1 on the left flange, two spacer 2 washers on the right screw holes"><figcaption></figcaption></figure>

Lay **spacer 1** on the left flange. Put one **spacer 2** washer on each of the two right-hand screw holes. They set the 0.8 mm gap between the housing halves.
{% endstep %}

{% step %}
### M7 — Close the housing

<figure><img src="../.gitbook/assets/asm_m7_upper.png" alt="Upper part lowered over both bearings, four countersunk screws"><figcaption></figcaption></figure>

1. Lower the **upper part** so that both bearings (the axle bearing and the bearing on the magnet gear) slide into its Ø10 bores.
2. Drive **4 × M3 × 20 countersunk screws** into the nuts captured in the lower part. Tighten them evenly, in a cross pattern.
{% endstep %}

{% step %}
### M8 — Check the finished encoder

<figure><img src="../.gitbook/assets/asm_m8_done.png" alt="Finished YUXI Encoder"><figcaption></figcaption></figure>

Turn the 24-tooth gear by hand. It should turn **smoothly, without binding**, and the magnet gear should make **two turns for every turn** of the 24-tooth gear.
{% endstep %}
{% endstepper %}

{% hint style="success" %}
**Done.** Slide the encoder onto the 6 mm wheel axle, clamp the 24-tooth gear to it, and plug the XH connector into your controller. The wiring rules are in [Electronics → Connecting to a microcontroller](electronics.md#connecting-to-a-microcontroller), typical setups in [Application examples](../applications.md).
{% endhint %}
