---
description: "Printer settings, part orientation and the G-code pauses that capture nuts, the magnet and a bearing inside the prints."
icon: print
---

# Printing guide

Six printed parts make one encoder. Three of them need a **pause during the print**, so you can drop a nut, the magnet or a bearing into a cavity before the printer closes it over.

<figure><img src=".gitbook/assets/pr_plate.png" alt="All encoder parts in print orientation"><figcaption><p>All encoder parts in print orientation, bed-facing side down.</p></figcaption></figure>

## Printer settings

The parts were designed and tested with these settings:

| Setting | Value |
| --- | --- |
| Printer | Prusa i3 MK3S |
| Nozzle | 0.2 mm |
| Material | PLA / PETG / ABS |
| Layer height | 0.1 mm |
| First layer height | 0.15 mm |
| Infill | Gyroid 35 % |
| Infill multiline | 3 |

{% hint style="info" %}
The fits (bearing seats, nut pockets, the magnet pocket) were calibrated on a Prusa i3 MK3S. On another printer you may need to adjust the tolerances to get the same fit.
{% endhint %}

## Parts overview

Layer heights below assume a 0.15 mm first layer and 0.1 mm for every other layer. If you use different layer heights, find the matching layer in your slicer preview.

| Part | Qty | Bed-facing surface | Pause |
| --- | :---: | --- | --- |
| Lower part | 1 | Bottom face with four square holes | **9.15 mm** (layer 91) — 4 × M3 square nut |
| Upper part | 1 | Large flat face with 2 large and 4 small round holes | — |
| Spacer 1 | 1 | Flat face | — |
| Spacer 2 | 2 | Flat face | — |
| 24-tooth driving gear | 1 | Large flat face | **5.95 mm** (layer 59) — 1 × M3 square nut |
| 12-tooth magnet gear | 1 | Large flat face | **3.35 mm** (layer 33) — magnet; **9.35 mm** (layer 93) — bearing |

## Adding a pause in PrusaSlicer

{% stepper %}
{% step %}
### Slice the part

Load the STL, place the bed-facing surface down, and slice.
{% endstep %}

{% step %}
### Find the pause layer

In the preview, drag the vertical layer slider to the height in the table. The open cavity is visible at that layer.
{% endstep %}

{% step %}
### Insert the pause

Click the **+** icon next to the slider and choose **Add pause print (M601)**. Repeat for the second pause on the magnet gear, then export the G-code.
{% endstep %}

{% step %}
### At the pause

When the printer stops, drop the insert in, press it flat, and resume. Keep your fingers clear of the hot nozzle.
{% endstep %}
{% endstepper %}

## Lower part

{% columns %}
{% column width="58%" %}
<figure><img src=".gitbook/assets/pr_pause_lower.png" alt="Lower part paused at 9.15 mm with four square nuts"><figcaption><p>Pause at 9.15 mm: four nuts into the corner pockets.</p></figcaption></figure>
{% endcolumn %}

{% column width="42%" %}
<figure><img src=".gitbook/assets/enc_low_exmpl.png" alt="Slicer preview of the lower part at the pause layer"><figcaption><p>Slicer preview at layer 91.</p></figcaption></figure>

* **Bed-facing:** the bottom face with four square holes.
* **Pause:** 9.15 mm / layer 91.
* **Insert:** 4 × M3 square nut, flat in the four corner pockets.

These nuts later take the M3 × 20 screws that close the housing.
{% endcolumn %}
{% endcolumns %}

## Upper part and spacers

No pauses. Print the upper part with the large flat face down: the face with two large bearing holes and four small screw holes. The spacers are flat plates — print them flat.

## 24-tooth driving gear

{% columns %}
{% column width="58%" %}
<figure><img src=".gitbook/assets/pr_pause_gear24.png" alt="Driving gear paused at 5.95 mm with one nut"><figcaption><p>Pause at 5.95 mm: one nut, standing on its edge.</p></figcaption></figure>
{% endcolumn %}

{% column width="42%" %}
<figure><img src=".gitbook/assets/driving_exmpl.png" alt="Slicer preview of the driving gear at the pause layer"><figcaption><p>Slicer preview at layer 59.</p></figcaption></figure>

* **Bed-facing:** the large flat face.
* **Pause:** 5.95 mm / layer 59.
* **Insert:** 1 × M3 square nut into the slot next to the bore.

The nut holds the screw that clamps the gear to the 6 mm wheel axle.
{% endcolumn %}
{% endcolumns %}

## 12-tooth magnet gear

This part needs **two pauses**. It also prints with its own **support ring**, which lets the layers above the bearing bridge across. Break the ring off when the print is done.

{% tabs %}
{% tab title="Pause 1 — magnet (3.35 mm)" %}
<figure><img src=".gitbook/assets/pr_pause_gear12_magnet.png" alt="Magnet gear paused at 3.35 mm"><figcaption><p>Pause at 3.35 mm: the Ø4 × 2 mm magnet drops into the centre pocket.</p></figcaption></figure>

* **Pause:** 3.35 mm / layer 33.
* **Insert:** the magnet that came with the AS5600 kit. A diametric magnet works in any orientation — just press it flat into the pocket.

<figure><img src=".gitbook/assets/driven_exmpl1.png" alt="Slicer preview at layer 33" width="420"><figcaption><p>Slicer preview at layer 33.</p></figcaption></figure>
{% endtab %}

{% tab title="Pause 2 — bearing (9.35 mm)" %}
<figure><img src=".gitbook/assets/pr_pause_gear12_bearing.png" alt="Magnet gear paused at 9.35 mm"><figcaption><p>Pause at 9.35 mm: an MR106ZZ bearing slides onto the printed shaft.</p></figcaption></figure>

* **Pause:** 9.35 mm / layer 93.
* **Insert:** 1 × MR106ZZ bearing, pushed down onto the shaft until it seats. The next layers print a lip over it and lock it on the shaft.

<figure><img src=".gitbook/assets/driven_exmpl2.png" alt="Slicer preview at layer 93" width="420"><figcaption><p>Slicer preview at layer 93.</p></figcaption></figure>
{% endtab %}
{% endtabs %}

{% hint style="success" %}
**After printing** you should have: a lower part with four captured nuts, a driving gear with one captured nut, a magnet gear with the magnet and a bearing inside, the upper part, and three spacers.
{% endhint %}
