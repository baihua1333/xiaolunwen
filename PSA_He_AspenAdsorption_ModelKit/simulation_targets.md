# Simulation Targets and Thesis Notes

## First Debug Targets

The first Aspen Adsorption case should aim for stable cyclic behavior, not maximum purity.

Initial target ranges:

- Product He purity: higher than feed He content, preferably above 5 mol% in the first working model
- He recovery: above 50% before optimization
- Cyclic steady state: less than 1% change in He purity and recovery over five consecutive cycles
- Pressure profiles: each bed should reach about 8 bar during ADS/RP and about 1 bar during BD/PG

## Expected Qualitative Trends

- Increasing adsorption pressure usually increases CH4/N2 loading and can improve He enrichment, but may increase gas inventory losses.
- Lower regeneration pressure improves desorption and product purity, but increases vacuum/compression energy.
- Longer adsorption time increases throughput at first, but too long causes CH4/N2 breakthrough into the He product.
- More purge improves bed regeneration and He purity, but lowers He recovery because product gas is consumed.
- Pressure equalization improves recovery by transferring light-end gas from the saturated bed to the regenerated bed.

## Recommended Figures

For a small paper or thesis section, generate:

1. Bed pressure versus time for Bed A and Bed B.
2. Outlet mole fraction of He, CH4, and N2 during adsorption.
3. He purity and recovery versus cycle number.
4. He purity/recovery tradeoff versus purge fraction.
5. He purity/recovery tradeoff versus adsorption pressure.
6. Axial loading profiles of CH4 and N2 at the end of adsorption and purge.

## Model Assumptions for Writing

Suggested wording:

```text
A two-bed six-step PSA process was modeled for helium enrichment from natural gas containing 90 mol% CH4, 9 mol% N2, and 1 mol% He. Zeolite 13X was selected as the adsorbent. The adsorption column was represented by a one-dimensional dynamic packed-bed model. Gas-phase axial convection, pressure drop, and solid-phase mass transfer were considered. Adsorption equilibrium was described by an Extended Langmuir model, and intraparticle mass transfer was approximated using the Linear Driving Force model. Helium was treated as a weakly adsorbed light component, while methane and nitrogen were preferentially retained on the adsorbent. The PSA cycle consisted of adsorption, pressure-equalization depressurization, blowdown, purge, pressure-equalization pressurization, and final repressurization.
```

## References to Cite

- May et al. reported direct helium recovery from CH4/N2/He natural-gas analogues using zeolite 13X and Aspen Adsorption with Extended Langmuir and LDF modeling. Their feed cases included 85/14/1 and 82.5/16/1.5 CH4/N2/He mixtures, which are close to this model basis.
- Use the final adsorbent/isotherm source you adopt for numerical parameter regression. The parameters in this kit are starting values for model construction and sensitivity analysis.

