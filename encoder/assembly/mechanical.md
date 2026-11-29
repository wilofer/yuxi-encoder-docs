---
description: "Build the housing: PCB nuts, board, XH connector, gears and bearings, spacers, upper part and the 6 mm axle."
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

The 24-tooth gear only rests on the bearing. It isn't fixed to anything yet; the axle does that in step M8.
{% endstep %}

{% step %}
### M5 — Gear and bearing into the upper part

<figure><img src="../.gitbook/assets/asm_m5_gear12.png" alt="Upper part turned over; 12-tooth gear and a bearing pressed into its two bores"><figcaption></figcaption></figure>

1. Turn the **upper part** over, inside facing up.
2. Push the bearing of the **12-tooth magnet gear** into its Ø10 bore. The magnet face points up now; it will face the sensor once the part is turned back.
3. Press the second **MR106ZZ bearing** into the other Ø10 bore, above where the 24-tooth gear will be.

Both are a press fit, so they stay in place when you turn the upper part back over.
{% endstep %}

{% step %}
### M6 — Spacers on the lower part

<figure><img src="../.gitbook/assets/asm_m6_spacers.png" alt="Spacer 1 on the left flange, two spacer 2 washers on the right screw holes of the lower part"><figcaption></figcaption></figure>

Lay **spacer 1** on the left flange of the lower part. Put one **spacer 2** washer on each of the two right-hand screw holes. They set the 0.8 mm gap between the housing halves.
{% endstep %}

{% step %}
### M7 — Close the housing

<figure><img src="../.gitbook/assets/asm_m7_upper.png" alt="Upper part with gear and bearing lowered onto the lower part, four countersunk screws"><figcaption></figcaption></figure>

1. Turn the upper part, with its gear and bearing, back over and lower it onto the lower part. The 12-tooth gear meshes with the 24-tooth gear, and the upper bearing sits on top of the 24-tooth gear.
2. Drive **4 × M3 × 20 countersunk screws** into the nuts captured in the lower part. Tighten them evenly, in a cross pattern.

{% hint style="warning" %}
At this stage the 24-tooth gear is **not fixed** to the construction. It just sits loose between its two bearings until the axle goes in.
{% endhint %}
{% endstep %}

{% step %}
### M8 — Insert and fix the 6 mm axle

<figure><img src="../.gitbook/assets/asm_m8_done.png" alt="6 mm axle pushed up through both bearings and the 24-tooth gear, set screw into the gear"><figcaption></figcaption></figure>

1. Push the **6 mm wheel axle** up through the lower bearing, the bore of the 24-tooth gear and the upper bearing.
2. Turn the gear until the small hole in its side faces out of the housing.
3. Screw an **M3 set screw** (5–6 mm long) into the nut captured in the gear, and tighten it onto the axle with a **1.5 mm hex key**.

Check: turn the axle by hand. It should turn **smoothly, without binding**, and the magnet gear should make **two turns for every turn** of the axle.
{% endstep %}
{% endstepper %}

{% hint style="success" %}
**Done.** Plug the XH connector into your controller. The wiring rules are in [Electronics → Connecting to a microcontroller](electronics.md#connecting-to-a-microcontroller), typical setups in [Application examples](../applications.md).
{% endhint %}
