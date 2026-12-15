# Security policy

This policy covers every repository of [Open Heavy Machinery](https://github.com/Open-Heavy-Machinery) that has no `SECURITY.md` of its own.

## What these tools are

Open Heavy Machinery makes tools for practice, development and regression testing: simulated machines, a reference controller, a bus bridge and viewers. They are not certified, and they make no claim to any functional-safety standard. **Never connect any of them to real machinery.** That includes a machine's CAN bus, a production ECU, or anything that can move, lift or carry a load or a person.

The safety requirements in the projects (for example open-crank's `docs/safety.md`) describe the reference controller on its simulated bench. They are not a hazard analysis of a real machine.

## Reporting a problem privately

Use GitHub's private vulnerability reporting. In the repository concerned, open **Security**, then **Report a vulnerability** (`https://github.com/Open-Heavy-Machinery/<repository>/security/advisories/new`). Only you and the maintainers see the report.

Report privately anything that could harm someone who uses these tools as documented. For example:

- an installer or script that runs code it did not pin, or that writes outside the places it documents (`~/.cache`, its own build directory);
- a workflow that could expose a secret or let a pull request run with write access;
- a document or default that leads a user to connect these tools to real machinery.

Ordinary bugs, including wrong results from a simulation or a failed acceptance criterion, can go in a public issue.

## What to expect

This is a small project, maintained on a best-effort basis. There is no fixed response time. A confirmed problem is fixed on `main` and in the next release. Older releases are not patched.
