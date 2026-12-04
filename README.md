# MySeasonalData

An archival portfolio project exploring seasonal patterns in financial time series and their relationship with selected macroeconomic indicators.

Developed as a high-school project in 2023–2024, this repository preserves the original Python scripts, selected data extracts, and generated outputs as a record of the project.

![MySeasonalData terminal](assets/images/msd-terminal.png)

## Project overview

The prototype includes analysis of historical asset returns by calendar period, monthly and quarterly macroeconomic series, correlation calculations, and JSON outputs intended for a terminal-based interface.

![Terminal engine](assets/images/terminal-engine.png)

## Repository layout

- **src/seasonality/** - seasonal analysis engine and Flask entry point.
- **src/macro_analysis/** - macroeconomic data preparation and asset correlation scripts.
- **src/data_preparation/** - scripts for assembling datasets, preparing ticker lists, and generating seasonal JSON outputs.
- **src/shared/** - shared ticker mappings and error messages.
- **data/reference/** - ticker lists, mappings, and asset reference files.
- **data/macro/processed/** - monthly and quarterly macroeconomic CSV extracts.
- **results/seasonality/** and **results/macro_analysis/** - example JSON outputs from the original project.
