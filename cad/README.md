# CAD of the robot

Plates, printed parts and the space of everything bought, as code. All sizes are in
millimetres. Each part of the robot has its own folder and its own output.

| Folder | What | State |
|---|---|---|
| `pod/` | display on its pan and tilt, camera, microphones, computer, battery | nearly done; nothing ordered |
| `rover/` | wheels, two plates, what stands between them | **do not cut**: waits for the arm |
| `arm/` | SO-ARM101 and our parts for it | **on hold**: not chosen |
| `robot/` | the three together: overview, and the checks between them | |
| `common/` | tools only: shapes, checks, STL and STEP, viewer, DXF, PDF | |

The pod needs nothing from the rover or the arm. What they must agree on is in
[`pod/interface.py`](pod/interface.py) and [`arm/interface.py`](arm/interface.py);
`robot` checks that both sides still match.

## Commands

From the project folder. `python` is `.venv-cad/bin/python`.

```bash
python cad/make.py pod        # check the pod, write its files
python cad/make.py rover
python cad/make.py arm
python cad/make.py robot
python cad/make.py all        # everything, also after a change in common/
```

Name a step to run only that one, such as `python cad/make.py pod view`:

| Step | Does |
|---|---|
| `numbers` | compares the sizes with each other |
| `check` | fit, movement, cables, screws, thickness on the solids. `--quick`: fewer steps while moving |
| `export` | STL and STEP of each printed part, and the print list. `export pan_tower` writes only that one |
| `view` | STEP of the whole part and its 3D viewer. `--explode`: also a STEP pulled apart |
| `plates` (rover) | the two plates as DXF, and the cut list |
| `paper` (robot) | paper sheets 1:1 and the parts list |
| `sheets`, `pictures` (pod), `pictures` (robot) | files in `docs/`, the robot's pictures also in `out/robot/`; only if you name them |
| `export`, `package` (arm) | files to print; only if you name them, because the arm is on hold |

`numbers`, `plates` and `paper` run with any python from 3.9 on, with nothing installed:
`python3 cad/make.py rover plates`.

The other steps need CadQuery, once:

```bash
python3.12 -m venv .venv-cad
.venv-cad/bin/pip install "cadquery==2.8.0" "cadquery-ocp==7.9.3.1.1" "matplotlib==3.11.2"
```

These are the versions the checks were run with. On an Intel Mac first run
`.venv-cad/bin/pip install "llvmlite==0.45.1" "numba==0.62.1"`: newer ones are not made for it.

## Output

`cad/out/` is not in git. Every folder has a `READ_FIRST.txt`.

| Folder | Look at |
|---|---|
| `out/pod/` | `viewer.html` (double-click), `PRINT_LIST.txt`, `parts/`, `pod.step` |
| `out/rover/` | `viewer.html`, `manifest.txt`, the two DXF files, `PRINT_LIST.txt`, `parts/`, `rover.step` |
| `out/arm/` | `viewer.html`, `arm.step` |
| `out/robot/` | `viewer.html`, `template.pdf`, `parts_list.txt`, `robot.step` |

The pod's files count from its own middle and its underside. The files of the rover, the
arm and the robot count from the middle of the rover's plates and the floor.

In `viewer.html`: drag to turn, wheel to zoom, right-drag to move. Click a part or a cable
to read about it, **hide shell** to look inside, **explode** to pull it apart. It is one
file and needs no network, so you can also send it to a phone. The list of gaps marks pairs
that fit into one another as `mate`: their distance means nothing.

Every solid has the same name in the STEP file, the viewer and the parts list. `view` reads
the STEP file again and fails if a name was lost.

## Where to change something

- **A size**: `<part>/params/`, one file for each group. A size marked `VERIFY` is not
  measured on a real part yet.
- **A shape**: `<part>/parts`. **Where it sits**: `<part>/model.py`.
- **A check**: `<part>/check.py`, for the pod in `pod/checks/`.

Why the rover is built as it is, and what to test on paper first: [`rover/README.md`](rover/README.md).
