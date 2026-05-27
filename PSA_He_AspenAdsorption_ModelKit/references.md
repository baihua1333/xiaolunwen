# References and Parameter Basis

## Primary Parameter Source

May et al. studied direct helium recovery from natural-gas analogues containing CH4, N2, and He using zeolite 13X and Aspen Adsorption.

Useful details from the paper for this model kit:

- Gas mixtures close to this case were studied, including CH4/N2/He feeds around 85/14/1 and 82.5/16/1.5.
- The dynamic column model used Aspen Adsorption.
- Adsorption equilibrium was represented with an Extended Langmuir model.
- Mass transfer was represented using a Linear Driving Force model.
- For zeolite 13X, the reported saturation capacities were 5.61 mol/kg for CH4 and 4.63 mol/kg for N2.
- The reported Langmuir pre-exponential parameters were 8.16e-7 kPa^-1 for CH4 and 4.85e-7 kPa^-1 for N2.
- The reported heat-of-adsorption value used for CH4 and N2 was 18.6 kJ/mol.
- Helium adsorption was treated as zero in the reference model.

Open manuscript:

```text
May et al., Direct helium recovery from natural gas by dual reflux pressure swing adsorption, Chemical Engineering Journal, 2022.
https://api.research-repository.uwa.edu.au/ws/portalfiles/portal/189408049/May_et_al._2022_Direct_helium_recovery.pdf
```

## Conversion Used in This Kit

For the simplified Aspen input table, the temperature-dependent Langmuir coefficient at 300 K was calculated as:

```text
b(T) = b0 * exp(Q / (R*T))
```

Where:

- `b0` is in kPa^-1
- `Q` is the positive heat of adsorption in J/mol
- `R = 8.314 J/mol/K`
- `T = 300 K`

The resulting coefficients are:

- CH4: 0.0014137 kPa^-1 = 0.14137 bar^-1
- N2: 0.00084025 kPa^-1 = 0.08402 bar^-1

