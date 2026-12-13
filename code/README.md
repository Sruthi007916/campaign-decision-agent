# Campaign Decision Agent

## Overview
A Python agent for campaign analysis, historical metric evaluation, ad ranking, and budget allocation.

## Requirements
- Python 3.10 or newer
- Python standard library

## Run
From the repository root:

    python code\main.py

This generates output.csv in the repository root.

## Evaluation
    python code\evaluation\main.py

## Modules
- data_store.py: SQLite data retrieval
- metric_engine.py: Performance calculations
- decision_engine.py: Candidate ranking
- creative_engine.py: Creative analysis
- main.py: Main execution pipeline
- evaluation/main.py: Output validation

## Usage
See evaluation/usage_report.md.

## Limitations
Structural validation does not prove campaign recommendation accuracy or causal lift.
