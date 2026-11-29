---
description: "A compact, 3D-printed magnetic rotary encoder for robot odometry, built around the AS5600 sensor."
icon: house
---

# YUXI Encoder

The **YUXI Encoder** measures how far an odometry wheel has turned. A 24-tooth gear on the 6 mm wheel axle drives a small 12-tooth gear that carries a magnet. An **AS5600** magnetic sensor under that gear reads the magnet's angle and turns it into a voltage between 0 and 3.3 V. A microcontroller reads that voltage and converts it into travelled distance.

The encoder is one of the building blocks of the **YUXI Odometry** set: two odometry pods (X and Y) plus the Pinpoint computer that turns the encoder signals into the robot's position. This site covers the encoder on its own — from buying the parts to a finished, tested unit.

<figure><img src=".gitbook/assets/ov_hero.png" alt="Assembled YUXI Encoder with its three-wire cable and XH connector"><figcaption><p>The assembled encoder: printed housing, 24-tooth driving gear, and a three-wire cable with an XH plug.</p></figcaption></figure>

{% hint style="success" %}
**Already have an encoder?** The [Quick start](quick-start.md) has the pinout, the wiring rules and code to read it on one page.
{% endhint %}

## Why it was made

The YUXI Encoder was created by **FTC Team UkrainiX #25709** to solve an accessibility problem that Ukrainian *FIRST* Tech Challenge teams face every season.

Because of the ongoing difficult circumstances in Ukraine, specialised FTC hardware from *FIRST*'s partners is much harder to get here. Official odometry systems such as goBILDA's run into availability, delivery and logistics problems that teams in neighbouring countries don't have. So the team designed an alternative that can be **manufactured and maintained locally**: printed parts plus a handful of components that can be bought from local shops.

{% hint style="info" %}
**Open for every team.** The hardware and software are released as open source. Any team with similar supply problems can build, repair, improve and adapt the encoder themselves. This follows the *FIRST* spirit of sharing knowledge and helping each other, and turns a local problem into a community resource.
{% endhint %}

Odometry needs an encoder on every tracking wheel, and it has to be accurate, robust and cheap enough to build several. The YUXI Encoder was designed around those goals:

* **Made and maintained locally.** Apart from a widely sold AS5600 breakout, three MR106ZZ bearings and standard M3 screws and nuts, everything is 3D-printed. A damaged part is reprinted, not re-ordered from abroad.
* **Contactless and wear-free.** The AS5600 senses the magnet's field through an air gap, so there are no brushes, slots or optical discs to wear out or get dirty.
* **Absolute angle, high resolution.** The sensor gives a 12-bit angle (4096 steps per magnet turn). The 2 : 1 gear pair doubles that to **8192 counts per wheel turn**.
* **Printable on a hobby printer.** Tuned on a Prusa i3 MK3S; nuts, magnet and one bearing are captured during the print, so nothing needs gluing.
* **A simple three-wire interface.** VCC, OUT and GND on a standard XH 2.5 mm connector — any microcontroller with an analog input can read it.

## How it works

<figure><img src=".gitbook/assets/ov_signal_chain.png" alt="Signal chain from the wheel to distance"><figcaption><p>From wheel rotation to distance.</p></figcaption></figure>

{% columns %}
{% column width="45%" %}
1. The wheel and its 6 mm axle turn the **24-tooth driving gear**, which is clamped to the axle.
2. The driving gear turns the **12-tooth magnet gear** twice as fast.
3. A **Ø4 × 2 mm diametric magnet** inside the 12-tooth gear rotates 2.3 mm above the AS5600 chip.
4. The **AS5600** outputs the magnet angle as a voltage, 0 V to 3.3 V per magnet turn.
5. The controller samples that voltage, counts the wrap-arounds and multiplies by the wheel circumference.
{% endcolumn %}

{% column width="55%" %}
<figure><img src=".gitbook/assets/ov_cutaway.png" alt="Section through the encoder"><figcaption><p>Section through both axes.</p></figcaption></figure>
{% endcolumn %}
{% endcolumns %}

## Key numbers

| | |
| --- | --- |
| Resolution | 8192 counts per wheel turn (12-bit sensor × 2 : 1 gearing) |
| Output | Analog, 0 V … 3.3 V, ratiometric to the supply |
| Supply | 3.3 V, three wires: VCC · OUT · GND |
| Size | 45.1 × 38.65 × 24.8 mm (50.6 mm long with the gear) |
| Axle | Ø6 mm, carried in two MR106ZZ bearings |
| Max. wheel speed without skipping | ≥ 15 000 rpm when read at least every 1 ms |

The full list is on the [Specifications](specifications.md) page.

## Build it

<table data-view="cards"><thead><tr><th></th><th></th><th data-hidden data-card-cover data-type="files"></th><th data-hidden data-card-target data-type="content-ref"></th></tr></thead><tbody><tr><td><strong>Bill of materials & tools</strong></td><td>Everything to buy for one encoder, with shop links.</td><td><a href=".gitbook/assets/cover-bom.png">cover-bom.png</a></td><td><a href="bill-of-materials.md">bill-of-materials.md</a></td></tr><tr><td><strong>AS5600 at a glance</strong></td><td>How the sensor works and what the encoder uses of it.</td><td><a href=".gitbook/assets/cover-as5600.png">cover-as5600.png</a></td><td><a href="as5600.md">as5600.md</a></td></tr><tr><td><strong>Printing guide</strong></td><td>Settings, orientations and the four G-code pauses.</td><td><a href=".gitbook/assets/cover-printing.png">cover-printing.png</a></td><td><a href="printing-guide.md">printing-guide.md</a></td></tr><tr><td><strong>Assembly guide</strong></td><td>Soldering the sensor and putting the housing together, step by step.</td><td><a href=".gitbook/assets/cover-assembly.png">cover-assembly.png</a></td><td><a href="assembly/README.md">README.md</a></td></tr><tr><td><strong>Application examples</strong></td><td>Odometry pods, robot layout and wiring.</td><td><a href=".gitbook/assets/cover-applications.png">cover-applications.png</a></td><td><a href="applications.md">applications.md</a></td></tr><tr><td><strong>Specifications</strong></td><td>Electrical and mechanical data, dimensions, speed limit.</td><td><a href=".gitbook/assets/cover-specs.png">cover-specs.png</a></td><td><a href="specifications.md">specifications.md</a></td></tr></tbody></table>

## Part of YUXI Odometry

The STL files, the STEP model of the pod and the Pinpoint computer firmware live in the YUXI Odometry repositories.

<a href="https://github.com/wilofer/yuxi-odometry-hardware" class="button primary" data-icon="github">Hardware repository</a> <a href="https://github.com/wilofer/yuxi-odometry-software-c" class="button secondary" data-icon="github">Software repository</a>
