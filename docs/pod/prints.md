# Pod: printed parts

PETG, layer 0.2. Print side, supports, walls and infill per part: `.venv-cad/bin/python cad/make.py pod export` writes them to `cad/out/pod/PRINT_LIST.txt`, and they go to the service with the files. Largest part: `display_housing`, 185.3 long.

**Do not print the shell or the lid yet:** the speaker will be chosen again ([pod](README.md), open points).

| Part | Qty | Size | Still waits for |
| --- | --- | --- | --- |
| `fit_test_block`, `fit_test_ring` | 1 + 1 | 89 × 62 × 14; Ø40 × 10 | **nothing: first order** |
| `pod_base_shell` | 1 | 160 × 184 × 66 | **the speaker, which is being chosen again;** Pi and UPS check, voice board, hub, converter, cables, fits |
| `pod_base_lid` | 1 | 160 × 184 × 10 | **the speaker, which is being chosen again;** Pi and UPS check, voice board, cables, fits |
| `pod_middle_plate`, `pod_cable_tray` | 1 + 1 | 119 × 165 × 12; 94 × 98 × 20 | Pi and UPS check, voice board, cables, fits |
| `pod_inner_cover`, `pod_cover_door` | 1 + 1 | 153 × 177 × 2; 22 × 55 × 2 | voice board, fits |
| `pod_hub_holder` | 1 | 15 × 99 × 36 | hub, fits |
| `pod_lid_collar` | 1 | 30 × 49 × 6 | cables, fits |
| `mic_head_top`, `mic_head_floor` | 1 + 1 | Ø80 × 13; Ø76 × 4 | voice board and ring, voice test, fits |
| `pod_charge_cap` | 1 | 50 × 20 × 26 | jack and angled adapter; needed on the rover only |
| `pan_tower`, `pan_tray`, `pan_hub`, `pan_spacer`, `pan_coupler` | 1 each | up to 80 × 80 × 82 | servo, cables, fits |
| `display_mast`, `vesa_bracket` | 1 + 1 | 71 × 56 × 131; 90 × 90 × 35 | servo, cables, weights, fits |
| `cable_bar` | 2 | 17 × 23 × 3 | cables, fits |
| `display_housing`, `display_housing_back`, `display_cable_cover` | 1 each | 132 × 185.3 × 22; 132 × 177 × 7; 37 × 82 × 27 | display with calipers, cables, fits |
| `display_top_rail`, `display_camera_adapter` | 1 + 1 | 19 × 132 × 8; 32 × 78 × 23 | camera, cables, fits |
| `wifi_mast_bracket`, `wifi_mast_post` | 1 + 1 | 72 × 56 × 58; 30 × 164 × 47 | Wi-Fi adapter, fits |

`arm_nut_frame` is on hold with the arm: do not print it.

**Material: PETG for all prints** (decided by the user). Never PLA: it creeps under load and in a warm room. ASA if a part sits near the motor heat. The pan tower, the display's mast and its yoke carry bending load, so the order's settings (walls, infill, print direction) are part of the design.

**You need:** digital calipers, an M3 fastener assortment, a filament dryer if you print PETG yourself in this climate, and a heated tip for the brass inserts.

## The print service (measurement 13)

**Ask the service:** can they press in the inserts? If not, you need a heated tip for them. That is not soldering, but it is the same tool. Ask too for their tolerance for PETG, their largest part, and how strong their PETG is across the layers, in MPa: the posts that hold the pod down pull that way.

- **Likely service (2026-12-28), not final:** 3Dmeo, Ho Chi Minh City: FDM, PETG, up to
  400 × 400 × 400, layers of 0.1, 0.2 or 0.3, infill 10 to 100 %. Their normal wall of 1.2 is
  too thin for these parts, so each order must carry the settings that
  `PRINT_LIST.txt` names. They publish no tolerance, no strength across the layers and
  nothing about inserts.
- **First order:** `fit_test_block` and `fit_test_ring`. Try them with a real 6808-2RS
  bearing, the inserts, the screws, an M4 nut and the two pins, then tell us which are too
  tight or too loose.
- **Pull test:** `fit_test_block` has one M3 insert in its end face, like the Wi-Fi mast's. Hang
  about 15 kg from a screw in it. We estimate a pull of up to 140 N and found no figure to
  compare with.
