# Research Development Notes

This document summarises the research activities and the technical assistance received during the project.

## Week 1: Elementary Cellular Automata

**Research activities**
- Implemented and examined elementary cellular automata.
- Studied Rule 90, Rule 110 and bitwise operations.
- Compared numerical results and generated patterns.

**Technical assistance**
- Claude and ChatGPT provided explanations of bitwise operations, rule tables and selected mathematical results.

## Week 2: Rule Classification

**Research activities**
- Investigated the classification of 256 elementary cellular automata.
- Examined density, activity and Wolfram's four classes.
- Compared the behaviour of 16 selected rules.

**Technical assistance**
- AI supported selected code implementations, debugging, plot preparation and result interpretation.

## Week 3: Sensitivity to Initial Conditions

**Research activities**
- Investigated Hamming distance and perturbation radius.
- Compared the propagation of initial perturbations across different rules.
- Examined numerical results and visualisations.

**Technical assistance**
- AI provided suggestions for four TODO functions, experiment execution, result organisation and written explanations.

## Week 4: Conway's Game of Life

**Research activities**
- Studied the B3/S23 rules and their implementation.
- Investigated still lifes, oscillators and spaceships.
- Executed the notebook in Google Colab and checked its results.

**Technical assistance**
- AI provided selected code suggestions, debugging assistance and ideas for written answers.

## Week 5: Random Initial Conditions

**Research activities**
- Investigated the influence of initial conditions on population density and activity.
- Examined statistical variability and different grid sizes.
- Executed experiments and compared numerical results.

**Technical assistance**
- AI assisted with selected TODO functions, additional experiment preparation, debugging and written explanations.

## Week 6: Stochastic Game of Life

**Research activities**
- Investigated independent and spatially clustered mortality.
- Selected lattice sizes of 60, 80, 100 and 200.
- Extended simulations to 3,000 steps.
- Examined density, activity and extinction behaviour.

**Technical assistance**
- AI supported code implementation, computational optimisation, figure preparation and execution of 480 simulations.

## Technical Review: November 2026

A technical review was conducted with Claude Opus 5.5.

The review included:
- Translation of six notebooks into English.
- Correction of documentation and execution issues.
- Re-execution and verification of the notebooks.
- Development of an independent simulation and testing framework.
- Execution of approximately 11,500 additional simulations.
- Preparation of numerical datasets, figures and repository documentation.
- Drafting of a preliminary scientific report for supervisor review.

The original scientific model and stored experimental results were preserved.

## Research Integrity

AI tools supported technical explanations, programming, computational experiments, verification and documentation.

The preliminary scientific report was AI-drafted for supervisor review. Any future journal manuscript will be prepared in accordance with the target journal's authorship and AI-use policies.

Further technical details are documented in `VALIDATION_REPORT.md` and `CHANGELOG.md`.


## Final Revisions (December 2026, Claude)
- The original code of the square area experiment was not available, so it
  was rewritten from the description in the paper and run again
  (analysis/square_experiment.py, results/square_runs.csv).
  Section 7.7 and Table 3 now use the numbers from this run.
- Figure 5 was redrawn so that the legend no longer covers a bar.
- For µ = 0, the one run with no repeat within 3000 steps (rep 14) was run
  longer: it has period 2 from step 3213.
- The LaTeX files were updated: notes under Figure 4 and Table 4, and the file references of the square experiment.
