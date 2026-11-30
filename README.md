# Airflow and thermal CFD of a 10 MW data hall (Ansys Icepak)

This is a steady CFD model of a contained data hall cooled by fan walls. Two of the eighteen
fan-wall units, in the extreme corners, are switched off, so this run is effectively an N−2
redundancy case: the hall running on 16 units after losing two. I wanted to answer two
questions. Does every rack get intake air inside the ASHRAE recommended range? And how well is the
cooling air being used? I judged the answers with the Rack Cooling Index (RCI) and the Return
Temperature Index (RTI).

The slides are in [presentation/DataHall_Airflow_Icepak.pptx](presentation/DataHall_Airflow_Icepak.pptx).
This page is the written version.

<img width="1194" height="847" alt="Streamline_FanWallUnit" src="https://github.com/user-attachments/assets/d797f11d-f6d9-4b7f-9e42-7bd0f8b0473f" />


## The short answer

| metric | value | what it means |
|---|---|---|
| RCI HI | 100 % | no rack intake above 27 °C (0 of 348) |
| RCI LO | 100 % | no rack intake below 18 °C |
| rack intake temperature | 18.5 / 20.0 / 23.4 °C (min / mean / max) | 3.7 K of margin at the warmest rack |
| RTI | 105 % | the racks pull about 5 % more air than is supplied, so some hot air recirculates |
| IT load | about 10.4 MW (about 30 kW per rack) | from rack airflow and the 13 K rack temperature rise |

Even with two cooling units down, temperature is not the problem: every rack is comfortably inside
the recommended envelope. The weak point is airflow balance. The 16 running units supply 4.5 % less
air than the IT equipment draws, so the cold aisles run at a slightly lower pressure than the hot aisles, and some
exhaust air is pulled back through the porous-jump containment panels.

## The model

| | |
|---|---|
| room | 34 × 36 m white space, 3.35 m to the ceiling, plus a 1.2 m return plenum above it |
| IT | 348 racks (0.6 × 1.0 × 2.1 m) in 12 rows of 29. The rows are back to back in pairs around 6 hot aisles |
| containment | hot aisles 1.12 m wide, closed with panels above the racks, panels along the rows and end doors. Each one is a porous-jump baffle (10 % free area, loss coefficient K = 249.5) rather than a solid wall, so the model includes the leakage real containment has (see below) |
| cooling | two fan walls along the long sides, 9 bays each. 16 units run at 40.92 m³/s with 18.33 °C supply (654.8 m³/s in total). The two units in the extreme corners are switched off (the south end of the right wall and the north end of the left wall), which makes this an N−2 case |
| return path | hot aisle → ceiling grilles (80 % open) → plenum → grilles over the side galleries → back of the fan walls |
| racks | recirculating openings, 2.285 kg/s each, intake face to exhaust face |
| air | ρ = 1.1614 kg/m³, μ = 1.84 × 10⁻⁵ Pa s, gravity on |
| mesh | 984 k hexahedral cells, 1.2 M nodes (Icepak HD mesher) |
| solver | Fluent pressure-based, steady, standard k-ε, 300 iterations |

### Containment leakage as a porous jump

Real hot-aisle containment is never airtight. Air gets through gaps at the panel joints, around
the doors, through cable cut-outs and between the rack tops and the ceiling panels. A solid wall
would make the containment perfect and hide exactly the effect I wanted to see. So every
containment surface is a porous-jump baffle: an infinitely thin plane with a quadratic pressure
loss,

Δp = K · ½ ρ v²,

where v is the velocity through the plane. With K = 249.5 and 10 % free area, a pressure
difference of 1 Pa across a panel drives about 0.08 m/s through it, and 5 Pa about 0.19 m/s. That
is small per square metre, but the containment has a large surface area. The leakage then depends
on the pressure difference the airflow balance sets up between the hot and cold aisles, which is
the physics the RTI result below turns on.

Icepak estimates the Reynolds number at 6.5 × 10⁵, so the flow is fully turbulent. The standard
k-ε model with wall functions is the usual choice for room-scale airflow like this. What matters
here is the bulk transport between the fan walls, the aisles and the racks, not near-wall detail.
Gravity is switched on because the plumes over the hot aisles and the warm layer under the ceiling
are partly buoyancy-driven.

The residuals fell to 7.6 × 10⁻⁵ (continuity) and 1.0 × 10⁻⁷ (energy). The global energy balance
closes: the supply side (760.5 kg/s × 13.65 K) and the rack side (795.1 kg/s × 12.99 K) both give
10.4 MW, within 0.5 % of each other.

<img width="1200" height="640" alt="residuals" src="https://github.com/user-attachments/assets/05fde03f-0161-4997-8c5b-cf0441525167" />


## How the air moves

<img width="1194" height="847" alt="Velocity_Contour_Height1 5m" src="https://github.com/user-attachments/assets/31e064a0-d604-4faa-9749-44f26616ba49" />

<img width="1194" height="847" alt="Velocity_Contour_X_17m_lateral" src="https://github.com/user-attachments/assets/e52bbb26-6d70-435e-b0ed-664077ca948e" />


Each fan wall throws a jet of about 5 m/s along every cold aisle. The jets from the two sides meet
near the middle of the hall, at x ≈ 17 m, where the air almost stops. Hot air leaves each contained
aisle through the ceiling grilles at 7–8 m/s, which is the fastest flow in the hall. It then turns
in the plenum towards the side galleries and drops to the back of the fan walls.

## Temperature

<img width="1194" height="847" alt="Temperature_Contour_Height1 5m" src="https://github.com/user-attachments/assets/83a72dde-f5df-4102-9835-c3aec1c80a46" />

<img width="1194" height="847" alt="Temperature_Contour_X_17m_lateral" src="https://github.com/user-attachments/assets/6ae7ab10-db63-451e-a3c7-bff05e8adc09" />


The cold aisles sit at 18–20 °C and the hot aisles at 32–35 °C, so over most of the hall the
containment keeps the two streams apart. There are two signs of leakage:

- warm tongues of 22–25 °C reaching into the cold aisles from the centre line, where the supply
  jets collide;
- in the vertical section, warm air sitting above the cold aisles between the rack tops and the
  ceiling, having come through the panels above the racks.

## Every rack intake

<img width="1440" height="1376" alt="rack_intake_map" src="https://github.com/user-attachments/assets/27811548-4dfb-474b-86c7-908790a0d404" />


<img width="1920" height="672" alt="rack_histograms" src="https://github.com/user-attachments/assets/59cb02db-0761-46ab-84c7-ebaa80c11130" />


<img width="1760" height="672" alt="intake_along_rows" src="https://github.com/user-attachments/assets/4c71ffd0-6445-4056-b20f-d9b612b786b2" />


The temperature rise across each rack is 13.0 ± 0.1 K everywhere, as expected with the same load
in every rack. So whether a rack runs warm is decided entirely by its intake temperature.

- The warmest intakes, up to 23.3 °C, are in the southern rows (z < 12 m), at x ≈ 12–14 m and
  x ≈ 20–21 m along the row. My reading is that this is where each fan-wall jet has lost its
  momentum but not yet reached the stagnation zone at the centre. The jet no longer delivers cold
  air there, so the racks draw in whatever is around them.
- Right at the centre (x ≈ 17 m) the two jets collide, recover static pressure and push cool air
  into the racks. That is the dip between the two peaks.
- The northernmost row stays at 18.5–19 °C along its whole length.
- The two cooling units that are off (the N−2 condition) sit at opposite corners: the south end of the right
  wall and the north end of the left wall. The warm southern rows face the right-hand gap. The
  north end does not show a matching effect, so the gap is unlikely to be the whole story. The
  jet pattern described above matters more. Comparing with a run where that unit is on would settle it.

## The metrics

RCI (Herrlin) measures how much of the rack population stays inside a temperature band, weighted
by how far the racks outside it exceed the limit. It uses the recommended limit (27 °C high, 18 °C
low) against the allowable limit (32 °C, 15 °C). Here no rack leaves the recommended band at
either end, so both RCI HI and RCI LO are 100 %.

RTI compares the temperature rise across the cooling system with the rise across the IT
equipment:

RTI = (T<sub>return</sub> − T<sub>supply</sub>) / (T<sub>exhaust</sub> − T<sub>intake</sub>) = 13.65 / 12.99 = 105 %

At steady state the same heat flows through both, so RTI is really the ratio of rack airflow to
supply airflow. Above 100 %, the racks move more air than is supplied, and the difference must be
recirculated exhaust air. Below 100 %, cold air bypasses the racks and goes straight back to the
cooling units.

The prescribed flows confirm this independently. The racks draw 348 × 2.285 = 795.1 kg/s and the
fan walls deliver 654.8 m³/s × 1.1614 = 760.5 kg/s, a ratio of 1.046 against RTI = 1.051.

<img width="1200" height="640" alt="fanwall_return" src="https://github.com/user-attachments/assets/5537e503-b4de-4a39-8a3f-8e2bc0b7c608" />


Return air reaches the fan walls at 31.1–32.5 °C. It is warmest at the south end, which is also
where the rack intakes run warmest.

A note on `data/rci_rti_results.csv`: the script that produced it also reports a volume-flux ratio
of rack to supply airflow of 97.9 %. That contradicts the 104.6 % above. It says itself that the
exported field had no density, so I trust the energy-based RTI and the prescribed mass flows instead.

## What N−2 tells us, and what I would recommend

With all 18 units running at the same setting, the supply would be 18 × 40.92 m³/s × 1.1614 kg/m³
= 855.5 kg/s against 795.1 kg/s of rack demand. That gives a flow ratio of about 0.93, so RTI would
be around 93 %: a little bypass, no recirculation. Losing two units moves the hall across the
balance point, from bypass to recirculation. The recirculation seen here is a consequence of the
failure case, not of the normal design.

1. The hall survives N−2. RCI stays at 100 % at both ends, with 3.7 K of margin at the warmest
   rack.
2. In an N−2 event, the remaining 16 units should ramp up by about 5 %, to around 43 m³/s each, to
   match rack demand. Fan walls are normally controlled on aisle differential pressure, and that
   control would do this on its own. It would bring RTI back to about 100 % and stop the hot-air
   leakage.
3. Seal the containment above the racks. It is the main leakage path, and blanking it makes the
   hall less sensitive to the airflow balance in any failure case.
4. Run the full-redundancy case (all 18 on) and other N−2 combinations, for example two units out
   on the same wall. That would show whether this corner pair is the worst case. The mid-row racks in
   the southern half are the ones to watch.

## Files

| path | contents |
|---|---|
| `presentation/` | the slide deck |
| `images/` | contour and streamline plots exported from Icepak / CFD-Post |
| `plots/` | plots made by `tools/analyse.py` |
| `data/case_setup.txt` | Icepak object export: fans, racks, grilles, openings, with geometry and settings |
| `data/rci_rti_results.csv`, `data/rci_rti_zones.csv` | metric summary and per-face temperatures and flows from the result |
| `data/rack_results.csv` | intake, exhaust and temperature rise for every rack, with position (written by the script) |
| `data/residuals.res` | solver residual history |
| `tools/analyse.py` | reads `data/` and makes everything in `plots/` (`python3 tools/analyse.py`, needs numpy, pandas and matplotlib) |

The Icepak project and the Fluent case and data files (about 1 GB) are not in the repository.
