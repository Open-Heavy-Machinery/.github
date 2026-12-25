<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="banner-light.svg">
    <img alt="Open Heavy Machinery" src="banner-light.svg" width="640">
  </picture>
</p>

<p align="center"><b>Open tools to practise and develop embedded control for machines you cannot keep at home, starting with heavy machinery.</b></p>

<p align="center">
  <a href="https://open-heavy-machinery.github.io">Website</a> ·
  <a href="https://open-heavy-machinery.github.io/open-wiki/">Wiki</a> ·
  <a href="https://open-heavy-machinery.github.io/open-wiki/demos/">Demos</a> ·
  <a href="https://open-heavy-machinery.github.io/open-rig/">Viewer</a> ·
  <a href="https://github.com/Open-Heavy-Machinery/open-tick">open-tick</a> ·
  <a href="https://github.com/Open-Heavy-Machinery/open-crank">open-crank</a> ·
  <a href="https://github.com/Open-Heavy-Machinery/open-rig">open-rig</a> ·
  <a href="https://github.com/Open-Heavy-Machinery/open-crane">open-crane</a> ·
  Apache-2.0 · <a href="https://github.com/Open-Heavy-Machinery/.github/blob/main/releases/ohm-1.0.md">OHM 1.0</a>
</p>

---

## How it started

I wanted to practise writing firmware for critical infrastructure the way it is really written: an STM32G431KB as the engine ECU of a Liebherr D936 and of a Mitsui MAN B&W 9S50ME, using every peripheral I wanted, against engines that answer back. Neither engine fits in an 8 m² apartment in Tokyo.

So I designed the engine instead. [open-crank](https://github.com/Open-Heavy-Machinery/open-crank) is a heavy-duty diesel that speaks J1939, with an engine ECU that has opinions and a plant that never cheats. Writing it meant writing everything around it as well:

- a clock that never reads the wall;
- scenarios as data;
- a bench that grades firmware by its frames;
- tests that can fail.

None of that cares whether the machine is a crane, a robot with four motors or a set of train doors. To the microcontroller it is all voltages on pins and frames on a bus. That part became [open-tick](https://github.com/Open-Heavy-Machinery/open-tick), the core every project here is built on.

The engines still do not fit in the apartment. The G431 no longer needs them to.

— [deivideich](https://github.com/deivideich), founder

## What we are building

To a microcontroller, the world is voltages on pins, edges with timing and frames on a bus. We are building that world in the open:

- **Plants that answer back.** Physics that never quietly helps the controller under test.
- **A core that keeps time.** It carries signals to real silicon, over a bus and on the pins.
- **A written statement of how faithful it is.** Each machine declares what it needs, each bridge declares what it guarantees, and a run that cannot be faithful is refused instead of passing quietly.

The goal: anyone with a cheap board can practise on machines they will never keep at home, and teams reach the real machine with code that has already felt a load.

## Projects

open-tick grows only when an application needs it. What is being built now is on the [public roadmap](https://github.com/orgs/Open-Heavy-Machinery/projects/1).

**New here?** The wiki's [demos](https://open-heavy-machinery.github.io/open-wiki/demos/) go from your browser to a board, each with what you will see and how long it takes, and its [walkthrough](https://open-heavy-machinery.github.io/open-wiki/walkthrough.html) explains why each piece exists, in the order the problems were met. The C API is documented from the headers by Doxygen: [open-tick's core](https://github.com/Open-Heavy-Machinery/open-tick/blob/main/docs/api/mainpage.md) and [open-crank's embedded control API](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/api.md#the-reference); a published copy per release is *planned*.

| Project | What it is | Status |
|---|---|---|
| [**open-tick**](https://github.com/Open-Heavy-Machinery/open-tick) | The beat a simulated machine keeps: one clock, scenarios as data, traces, CAN and CAN FD bridges with transport faults (lost, delayed, jittered and corrupted frames, bus-off), frame logs that record every frame with its step and its time on the bus, an oracle that grades a controller by the frames it sends and writes its verdicts, in C11; and a Tang Nano 20K bridge that puts the machine on a microcontroller's pins (a 60−2 crank and a cam out, injector pulses captured), with the bridge's clock pacing the run, a budget of every run's timing and a fidelity contract that refuses a run the bridge cannot hold. Machines are described as YAML profiles (parameters, wiring and provenance, never equations), compiled to C at build time, and a value without a provenance fails the build. A physics engine can run beside the machine as a [co-simulation peer](https://github.com/Open-Heavy-Machinery/open-tick/blob/main/docs/cosim-protocol.md): its own process, in lockstep, one exchange of named values per step, refused at the handshake when the two sides disagree; the reference peer is Python's standard library, and the round trip is a few microseconds. A Raspberry Pi Pico bridge comes when open-robots starts. | v0.6.0 done |
| [**open-crank**](https://github.com/Open-Heavy-Machinery/open-crank) | A heavy-duty diesel that answers back over J1939: plant, simulated engine ECU, hydraulic load and a reference controller that runs on an STM32G431 board over a real CAN bus, and an acceptance suite that grades any controller by its CAN frames, faults included: transport faults, corrupted requests, the engine's diagnostics (DM1) and a watchdog, with numbered safety requirements traced to tests. Every run can write its frames to a frame log, and the bus contract is a DBC. One command builds, programs and tests the board, so you can [check your own bench](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/guide.md#run-the-demo-on-a-real-board). At [Level 2](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/guide.md#level-2-your-firmware-as-the-engine-ecu) your firmware is the engine's own ECU: it reads the crank and cam from open-tick's bridge and its injector pulses fuel the plant, cylinder by cylinder; the reference ECU holds speed in a closed loop on a NUCLEO-G431KB. A machine can have [two engines on one J1939 bus](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/bus-interface.md#address-claiming-j1939-81), which find each other by J1939-81 address claiming: the reference controller follows its engine by NAME, on `vcan` and on the board. The machines are open-tick profiles. A second kind of engine runs on the same bench through one plant interface: [a marine two-stroke](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/ROADMAP.md#v06-marine-2-stroke-plant-and-extracting-the-plant-interface), modelled on a RO-RO ship's Mitsui-MAN B&W 9S50ME-C, on a fixed-pitch propeller. It starts on air and reverses under its own ME-style engine control system, which takes open-crank's own `OC_ME_*` messages, not J1939; your firmware is the bridge's remote control, and the reference propulsion controller passes on `vcan` and on the board. Four generator sets run on [a ship's electrical plant](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/ROADMAP.md#v07-electrical-plant-and-power-management): one switchboard, droop sharing, a synchronism check, reverse-power and overload protection, behind a load port that the pump and the propeller share. Your firmware is the power management system, and the reference PMS recovers from a blackout, synchronises and shares the load on `vcan` and on the board. At v0.8 [Level 1 governs Level 2](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/guide.md#level-1-governs-level-2-v08): a machine controller, as its own process on the bus, sends TSC1 and the pump command to the engine ECU on the board, each graded by its own criteria, and the reference controller's anti-stall keeps the engine running through a hoist lever step. At v0.9 [the machine moves](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/ROADMAP.md#v09-the-cranes-kinematics): a two-engine mobile crane whose superstructure engine turns one load-sensing pump for hoisting, slewing, luffing and telescoping, with open-crank's own `OC_CRANE_*` messages. The reference controller shares the pump's flow, raises the engine's speed with it and limits the load moment, and the reference engine ECU claims its address, on `vcan` and on the board. At v1.0 the units your firmware calls are [a public API](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/api.md) kept under semantic versioning, and both levels run on boards at once: the reference controller on a second NUCLEO-G431KB governs the reference engine ECU on the first. At v1.1 [the crane's mechanics come from MuJoCo](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/acceptance.md#the-crane-with-mujoco-v11), a physics engine it does not write, in lockstep behind the load port, while the hydraulics and the controller stay in C; with the reference controller on a board against MuJoCo in real time, every criterion passes. At v1.2 [the crane runs free](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/acceptance.md#free-operation-v12): a cab of your own on the bus drives its levers, with no script, and the oracle grades only what must hold whatever the operator does. At v1.3 [the limiter's cut holds](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/safety.md#sr-43-the-lmbs-cut-is-held-until-the-lever-returns-to-neutral-f-144): found on the board with a person at the cab, a movement the load moment limiter cut stays cut until its lever returns to neutral. | v1.3.0 done, runs on open-tick |
| [**open-rig**](https://github.com/Open-Heavy-Machinery/open-rig) | A static browser viewer for open-tick traces: one trace, or two on the same time axis, with a layout from the application, the oracle's verdicts drawn over them, and the bus beside them: every frame decoded with the application's DBC, J1939 included. Its cluster strip shows what the cab's instruments would show, read from the bus, and a play head replays the run. Its kinematic view draws the machine at the play head as a chain of joints, from the trace. It runs in your browser, [served from GitHub Pages](https://open-heavy-machinery.github.io/open-rig/); nothing is uploaded. | v0.5 |
| [**open-crane**](https://github.com/Open-Heavy-Machinery/open-crane) | A mobile crane in [MuJoCo](https://mujoco.org): drive it, set it up on its outriggers and lift a container, under its own load moment indicator. For open-crank it is three things. A [puppet view](https://github.com/Open-Heavy-Machinery/open-crane/blob/main/docs/puppet-view.md) shows open-crank's crane moving, live from the CAN bus or from a trace, listening only. A [co-simulation peer](https://github.com/Open-Heavy-Machinery/open-crane/blob/main/docs/cosim.md) computes that crane's mechanics in lockstep with open-crank's bench, over open-tick's link, on a model shaped like open-crank's own; one run's states are byte-identical on every machine measured. A [virtual cab](https://github.com/Open-Heavy-Machinery/open-crane/blob/main/docs/cab.md) lets a person operate that crane from a page in the browser, a node of its own on the bus, with the instruments a cab shows. | v0.4.1 done |
| [**open-robots**](https://github.com/Open-Heavy-Machinery/open-robots) | Simulated robots that you drive by commanding their motors. The first is a four-wheel mecanum base in [MuJoCo](https://mujoco.org), with every roller modelled and four simulated ODrive S1 motor controllers on a CAN bus. Your controller, or the reference one, moves it on `vcan`. It has no sensors yet, and has not been compared with a real robot. | v0.1.0 |

```mermaid
flowchart BT
    T["open-tick<br/>time · scenarios · traces · bridges · oracle"]
    C["open-crank<br/>diesels, a marine two-stroke, a ship's power plant"]
    R["open-robots<br/>a mecanum base, its motors on CAN"]
    N["open-crane<br/>a crane in MuJoCo"]
    M["your microcontroller<br/>any board, RTOS or language"]
    C --> T
    R --> T
    N <-->|"co-simulation"| C
    M <-->|"CAN · pins"| T
```

## How we work

- **The plant answers honestly.** Physics in the plant, decisions in a separate ECU. If the engine stays alive, your controller kept it alive.
- **The same source runs on a laptop and on a board.** The reference controller builds for a Cortex-M4F on every push; a stray `printf` or `double` fails the build.
- **Tests that can fail.** CI breaks each safety behaviour on purpose and requires the tests to notice. Refactors are checked by comparing every scenario's trace, byte for byte.
- **Every number has a source.** Parameters are marked as sourced, estimated or inherited. Representative, never presented as calibrated.
- **Generality is earned.** open-tick was extracted from open-crank only when all six of open-crank's scenarios still produced byte-identical traces.
- **No claim stronger than the code.** Anything that does not exist yet is marked *planned*.

## Get involved

Early, and the right moment to shape it. What is already stable and what still moves is in [OHM 1.0](https://github.com/Open-Heavy-Machinery/.github/blob/main/releases/ohm-1.0.md), part by part. A well-argued issue is worth more than a pull request right now.

- **Source a parameter.** Do you have bench access to a D936-class or MAN B&W-class engine? Correct a number in open-crank's [parameters.md](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/parameters.md) and cite where it comes from.
- **Check a layout.** Own a copy of SAE J1939-71? Compare it with the [bus interface](https://github.com/Open-Heavy-Machinery/open-crank/blob/main/docs/bus-interface.md).
- **Bring a controller.** Point your own firmware at the simulated engine and tell us what broke.
- **Name the next machine.** Cranes, robots, trains, gensets: open an issue on [open-tick](https://github.com/Open-Heavy-Machinery/open-tick/issues) with the machine you would practise on and the signals its controller sees.

## About AI usage

AI-assisted implementation and human-verified architecture. System architecture, safety requirements, physical HIL bench setup, and acceptance criteria are human-authored; code generation tools are used to accelerate boilerplate and implementation under automated CI verification.

## Safety

These are tools for practice, development and regression testing. They are not certified, and they are never to be connected to real machinery.

<sub>Apache-2.0. Not affiliated with Liebherr, MAN Energy Solutions or Mitsui E&S; engine designations are used nominatively to identify the class of engine being modelled. SAE J1939 is a paywalled standard; no specification text is redistributed.</sub>
