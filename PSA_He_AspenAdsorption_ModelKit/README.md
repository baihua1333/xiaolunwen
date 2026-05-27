# Natural Gas PSA Helium Recovery Model Kit

This folder is a build package for reproducing a two-bed, six-step PSA helium recovery process in Aspen Adsorption.

## Case Basis

- Feed composition: CH4 90 mol%, N2 9 mol%, He 1 mol%
- Feed phase: gas
- Feed temperature: 300 K
- Adsorption pressure: 8 bar
- Regeneration pressure: 1 bar
- Beds: two identical packed beds
- Cycle: six steps with one pressure equalization
- Adsorbent: zeolite 13X, selected as a literature-backed default for CH4/N2/He PSA simulation
- Product: He-rich light product from the top of the adsorption bed

## Folder Contents

- `aspen_adsorption_build_steps.md`: step-by-step setup guide for Aspen Adsorption.
- `cycle_schedule.csv`: two-bed six-step PSA schedule.
- `component_basis.csv`: feed components and Aspen component IDs.
- `bed_parameters.csv`: packed-bed geometry and transport parameters.
- `isotherm_parameters_extended_langmuir.csv`: initial Extended Langmuir parameters.
- `ldf_mass_transfer.csv`: initial LDF mass-transfer coefficients.
- `stream_and_valve_basis.csv`: stream, pressure, and valve basis.
- `valve_state_matrix.csv`: binary valve schedule for Aspen Adsorption cycle setup.
- `references.md`: literature source and parameter conversion notes.
- `simulation_targets.md`: expected outputs, sensitivity variables, and thesis-writing notes.
- `process_flow_mermaid.md`: simple process-flow diagram for reports.
- `Aspen_PSA_He_Model_Input.xlsx`: spreadsheet version of the main CSV input tables.

## Important Notes

Aspen Adsorption project files are proprietary and normally must be created inside Aspen Adsorption. This kit is therefore not a native `.ads` or `.bkp` file. It is a structured parameter-and-procedure package that can be copied into Aspen Adsorption to build the case.

The isotherm and kinetic values are suitable for a first simulation and thesis-method demonstration. For publishable numerical results, fit the parameters to your chosen adsorbent data or cite the final source used for parameter regression.

## Recommended First Run

1. Build a single-bed model first and run an adsorption breakthrough test.
2. Duplicate the bed to create Bed A and Bed B.
3. Add valves and step logic according to `cycle_schedule.csv`.
4. Run cyclic simulation for at least 40 to 80 cycles.
5. Check cyclic steady state by monitoring He purity/recovery changes between cycles.

## Key Performance Indicators

- He product purity:

```text
Purity_He = n_He,product / (n_CH4,product + n_N2,product + n_He,product)
```

- He recovery:

```text
Recovery_He = n_He,product / n_He,feed
```

- Adsorbent productivity:

```text
Productivity = n_He,product / (adsorbent_mass * cycle_time)
```
