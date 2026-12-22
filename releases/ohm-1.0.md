# OHM 1.0

**OHM 1.0 is a set of versions of the Open Heavy Machinery projects that are tested together.** Each project keeps its own version number, the way a Linux distribution ships packages with their own versions. OHM 1.0 does not mean that every project is at 1.0.0. It means that these four versions work together, that CI proves it every week, and that the parts listed as *stable* below will not break before OHM 2.0.

## In one minute

- **What it is.** A crane and its diesel engine, simulated on your PC. Your firmware talks to them over a CAN bus with real J1939 messages, as it would inside the real machine. A referee, the oracle, grades your firmware by the messages it sends.
- **Try it, no hardware.** On Linux, from a clone of [open-crane](https://github.com/Open-Heavy-Machinery/open-crane): `tools/try.sh`. It builds and installs everything in `~/.cache` without sudo, tells you the three lines to create the virtual bus (`vcan0`) if it is missing, and opens a cab in your browser to drive the crane. Ctrl+C prints the oracle's verdicts.
- **New to all of this?** [How it works](https://open-heavy-machinery.github.io/how-it-works/), in nine steps with a picture each.
- **Not certified.** These are tools for practice, development and regression testing. Never connect any of this to real machinery.

## The versions

| Project | Version | What it is | Maturity |
|---|---|---|---|
| [open-crank](https://github.com/Open-Heavy-Machinery/open-crank) | [v1.3.0](https://github.com/Open-Heavy-Machinery/open-crank/releases/tag/v1.3.0) | The diesel engine, the machines around it (the crane among them), the bench and a reference controller | the embedded control API and the bus contract *stable*; the simulator, the runners and the tools *tested*; the boards *experimental* |
| [open-tick](https://github.com/Open-Heavy-Machinery/open-tick) | [v0.6.0](https://github.com/Open-Heavy-Machinery/open-tick/releases/tag/v0.6.0) | The clock, scenarios, transport faults, the oracle, and the bridges to real hardware | the scenario format *stable*; the C core, the file formats and the co-simulation link *tested*; the FPGA bridge *experimental* |
| [open-crane](https://github.com/Open-Heavy-Machinery/open-crane) | [v0.4.2](https://github.com/Open-Heavy-Machinery/open-crane/releases/tag/v0.4.2) | The crane in MuJoCo, and the cab in your browser | the cab, the co-simulation peer and `tools/try.sh` *tested*; the crane's numbers *experimental* |
| [open-rig](https://github.com/Open-Heavy-Machinery/open-rig) | [v0.5](https://github.com/Open-Heavy-Machinery/open-rig/tree/v0.5) | The replay of a run in your browser | the viewer *tested* |

The exact commits are in [ohm-1.0.json](ohm-1.0.json). open-crank `v1.3.0` carries open-tick `v0.6.0` as its submodule, and open-crane carries copies of open-tick's peer (`v0.6.0`) and open-crank's crane profile, pinned by SHA-256. CI checks that all of these agree.

## What the words mean

- ***stable***: it does not change in a way that breaks you before OHM 2.0. For open-crank's API this is [Semantic Versioning](https://github.com/Open-Heavy-Machinery/open-crank/blob/v1.3.0/docs/api.md), as open-crank has promised since 1.0.0.
- ***tested***: CI runs it on every push, and it is graded by the same criteria everywhere it runs. It can change between releases, and each change is in that project's changelog or roadmap.
- ***experimental***: it works on the reference bench or in the configuration that was measured, not in CI. It can change, or go.

Anything marked *(planned)* does not exist yet.

## What OHM 1.0 promises

These three do not break before OHM 2.0:

1. **The embedded control API**: open-crank's codec headers and the call pattern of its four reference units, as [docs/api.md at v1.3.0](https://github.com/Open-Heavy-Machinery/open-crank/blob/v1.3.0/docs/api.md) declares them. This is what your firmware compiles against.
2. **The scenario format**: `time_s,signal,value`, with comments and blank lines ([open-tick, ARCHITECTURE §3.3](https://github.com/Open-Heavy-Machinery/open-tick/blob/v0.6.0/ARCHITECTURE.md#33-scenarios-scenarioh)), and the signals that open-crank `v1.3.0`'s machines accept ([open-crank, ARCHITECTURE §4.6](https://github.com/Open-Heavy-Machinery/open-crank/blob/v1.3.0/ARCHITECTURE.md#46-runtime-simruntime)). A scenario you write for OHM 1.0 runs on every OHM 1.x.
3. **The bus contract**: every message, its identifier, layout, scale and period, as [bus-interface.md at v1.3.0](https://github.com/Open-Heavy-Machinery/open-crank/blob/v1.3.0/docs/bus-interface.md) and [open-crank.dbc](https://github.com/Open-Heavy-Machinery/open-crank/blob/v1.3.0/open-crank.dbc) give it. A controller that passes against OHM 1.0 sees the same frames on every OHM 1.x.

## What it does not promise

- **open-tick's C API** and its file formats (traces, criteria, verdicts, frame logs, profiles) are versioned by open-tick, which is not at 1.0 yet.
- **The runners' options and their printed text**, and every tool in `tools/`.
- **The simulated machines' numbers.** A parameter can change when a better source is found; the criteria say what must hold.
- **open-crane's model**, which is not a replica of the real machine, and **open-rig's page**.
- **Anything on a board** (Level 1 and Level 2): it is measured on the reference bench, not in CI.

## How CI proves it

[`ohm-1.0.yml`](../.github/workflows/ohm-1.0.yml) checks out the four projects at the commits in [ohm-1.0.json](ohm-1.0.json), on every change to this file and every Monday, and runs:

1. **the pins agree:** this page and the JSON name the same versions; open-crank's open-tick submodule is open-tick's commit; open-crane's copies match open-tick's and open-crank's files (`tools/vendor.py --check`);
2. **the demo on a virtual bus:** open-crank's reference controller and `hoist_step` on `vcan0`, every criterion passed, with the trace, the verdicts and every frame written;
3. **the crane in MuJoCo:** open-crank's `crane_mj` scenarios with open-crane's peer;
4. **open-rig opens the files of step 2**, with open-crank's layout and DBC, in headless Chrome;
5. **`tools/try.sh`** from an empty cache, as a newcomer runs it.
