# For the agent

3D printed parts for the 1994-2004 S10 and Sonoma. Models are made by the Python scripts in `src/`, printable files are in `stls/`, and `README.md` explains each part.

## The garage repo

The `garage` repo is the 3D model and repair guide for Kinger, Queenie and the Yaris: https://github.com/RivasMario/garage (cloned beside this repo as `../garage`; if it is there, use the local copy, which can be newer than GitHub).

| Need | Look in |
|---|---|
| Overview: status, jobs, specs, wiring in one file | `docs/fleet-digest.md` |
| Kinger | `cars/gmc-sonoma-1995-ext/data/` |
| Queenie | `cars/gmc-sonoma-1995-reg/data/` |
| Yaris | `cars/toyota-yaris-2015/data/` |
| Rules before changing anything there | `AGENTS.md`, `docs/cross-ai-sync.md` |

In each `data/` folder: `jobs.js` and `procedures.js` (steps), `parts.js` (torques, sizes), `circuits.js` (wire colors and routes), `checks.js` (fault finding).

- A value marked `'check'` is not confirmed on the truck. Say so, and never state it as fact.
- Positions and sizes in the 3D models are partly estimates. Don't take fit dimensions from them.
- Take print dimensions from this repo's own scans and measurements.
