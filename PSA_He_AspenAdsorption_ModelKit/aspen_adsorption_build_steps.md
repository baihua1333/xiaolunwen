# Aspen Adsorption Build Steps

## 1. Create Components

Add the following components:

- Methane: `METHANE` or `CH4`
- Nitrogen: `NITROGEN` or `N2`
- Helium: `HELIUM` or `HE`

Use an ideal gas property method unless your Aspen package already has a natural-gas property method configured. For this pressure range and a first PSA model, ideal gas behavior is acceptable for establishing the dynamic PSA workflow.

## 2. Create Packed Bed Model

Create one adsorption bed model, then duplicate it as Bed A and Bed B.

Recommended model options:

- Flow model: one-dimensional axial plug flow
- Gas phase: dynamic material balance
- Solid phase: adsorbed-phase loading with LDF mass transfer
- Energy balance: start isothermal; then switch to non-isothermal after the cycle works
- Pressure drop: Ergun equation
- Axial dispersion: enabled if available; otherwise use plug-flow default
- Adsorption equilibrium: Extended Langmuir
- Adsorption kinetics: Linear Driving Force

Coordinate convention:

- Bottom: feed/heavy end
- Top: light product end
- Adsorption step: feed enters bottom, He-rich product exits top
- Blowdown step: gas exits bottom counter-currently
- Purge step: He-rich purge gas enters top and waste exits bottom
- Pressure equalization: top-to-top connection to conserve He-rich gas

## 3. Enter Adsorbent and Bed Parameters

Use `bed_parameters.csv` as the initial basis. Set both beds to identical parameters.

Suggested starting discretization:

- Axial nodes: 40
- Initial bed temperature: 300 K
- Initial bed pressure before cycle: 1 bar
- Initial gas composition in regenerated bed: He-rich or inert initialization

If convergence is difficult, start with 20 nodes and isothermal operation, then increase model detail.

## 4. Enter Equilibrium Parameters

Use `isotherm_parameters_extended_langmuir.csv`.

The model form is:

```text
q_i = qsat_i * b_i * P_i / (1 + sum_j b_j * P_j)
```

Where:

- `q_i`: loading of component i, mol/kg
- `qsat_i`: saturation capacity, mol/kg
- `b_i`: Langmuir affinity, 1/bar
- `P_i`: partial pressure, bar

Helium is treated as weakly adsorbed. A very small affinity is used to keep the equation numerically well-defined.

## 5. Enter LDF Kinetics

Use `ldf_mass_transfer.csv`.

The model form is:

```text
dq_i/dt = k_LDF,i * (q_i_star - q_i)
```

Start with the same order of magnitude for CH4 and N2, and a higher apparent coefficient for He because it is nearly non-adsorbing.

## 6. Add Streams and Valves

Create the following external streams:

- Feed: CH4/N2/He = 0.90/0.09/0.01, 8 bar, 300 K
- Light product: exits from adsorption-bed top
- Waste: exits from blowdown/purge-bed bottom
- Purge source: a fraction of light product, or a fixed He-rich stream for the first debug run

Add valves for:

- Feed to Bed A bottom
- Feed to Bed B bottom
- Bed A top to product
- Bed B top to product
- Bed A top to Bed B top for pressure equalization
- Bed B top to Bed A top for pressure equalization
- Bed A bottom to waste
- Bed B bottom to waste
- Product/purge gas to Bed A top
- Product/purge gas to Bed B top
- Repressurization to Bed A
- Repressurization to Bed B

Use `stream_and_valve_basis.csv` for initial pressures and valve states.

## 7. Define Six-Step Cycle

Use `cycle_schedule.csv`.

One bed sequence is:

```text
ADS -> EQ_D -> BD -> PG -> EQ_R -> RP
```

Where:

- `ADS`: adsorption/product step
- `EQ_D`: equalization depressurization, donating gas to the other bed
- `BD`: counter-current blowdown to low pressure
- `PG`: low-pressure purge using He-rich product gas
- `EQ_R`: equalization pressurization, receiving gas from the other bed
- `RP`: final repressurization to adsorption pressure

## 8. Run Strategy

Recommended progression:

1. Run one adsorption breakthrough simulation.
2. Run one full cycle with fixed purge gas.
3. Enable product-gas purge.
4. Run 40 to 80 cycles.
5. Compare cycle-to-cycle He purity, He recovery, and pressure profiles.

## 9. Main Sensitivity Variables

Use the following for thesis figures:

- Adsorption pressure: 5, 8, 12, 16 bar
- Desorption pressure: 0.2, 0.5, 1.0 bar
- Adsorption time: 60, 90, 120, 180 s
- Purge/feed ratio: 0.02, 0.05, 0.10, 0.15
- Equalization time: 5, 10, 20 s
- Bed length: 0.5, 1.0, 1.5 m

