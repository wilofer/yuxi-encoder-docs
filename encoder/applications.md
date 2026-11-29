---
description: "Where the encoder is used: odometry pods, X/Y layout on a robot and the Pinpoint computer."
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

## Using your own microcontroller

The encoder also works on its own with any microcontroller that has an analog input. See [Connecting to a microcontroller](use/connecting.md) for the wiring rules and [Reading the encoder](use/reading.md) for code and the details that matter.

## Other uses

Anything that turns a 6 mm shaft can be measured the same way:

* **Arm or turret joints** — absolute angle within one magnet turn, plus turn counting.
* **Wheel or roller speed** — differentiate the distance over time.
* **Manual input knobs** — a smooth, contactless "infinite" knob.
