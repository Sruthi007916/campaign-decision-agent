# Campaign Decision Agent

A Python-based campaign decision support system developed for the HackerRank Orchestrate December 2026 challenge.

The system analyzes campaign delivery data, evaluates available performance evidence, checks decision constraints, and generates structured campaign recommendations.

## Project Overview

Digital advertising campaigns generate large amounts of delivery and performance data. Making campaign decisions requires evaluating available evidence, checking constraints, and understanding where additional information is needed.

Campaign Decision Agent processes campaign requests and supporting data to produce structured, evidence-aware recommendations.

## Key Features

- Campaign data processing using Python.
- SQLite database and CSV data handling.
- Campaign performance metric evaluation.
- Decision constraint checking.
- Candidate evaluation and ranking.
- Creative recommendation generation.
- Evidence-aware decision-making.
- Structured CSV output generation.
- Evaluation and usage reporting.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| SQLite | Campaign data storage |
| CSV | Input and output data |
| JSON | Structured decision data |
| Git and GitHub | Version control |

## Project Structure

```text
campaign-decision-agent/
│
├── code/
│   ├── main.py
│   ├── data_store.py
│   ├── metric_engine.py
│   ├── decision_engine.py
│   ├── creative_engine.py
│   ├── requirements.txt
│   ├── README.md
│   │
│   └── evaluation/
│       ├── main.py
│       ├── create_usage_report.py
│       ├── evaluation.md
│       └── usage_report.md
│
├── .gitignore
└── README.md
```

## How It Works

1. Loads campaign requests and supporting campaign data.
2. Processes available delivery and performance information.
3. Evaluates relevant campaign metrics.
4. Checks campaign constraints and evidence availability.
5. Evaluates eligible campaign candidates.
6. Generates creative recommendations.
7. Produces structured decision results in CSV format.

## Getting Started

### Prerequisites

- Python 3.10 or later
- Git
- Authorized challenge input dataset

### Installation

Clone the repository:

```bash
git clone https://github.com/Sruthi007916/campaign-decision-agent.git
```

Move into the project directory:

```bash
cd campaign-decision-agent
```

### Input Data

The challenge dataset is not included in this public repository.

To execute the application, place the authorized challenge input files in the expected `dataset/` directory structure.

### Run the Application

```bash
python code/main.py
```

The application processes the available campaign requests and generates `output.csv` in the project root.

## Evaluation

The project includes evaluation scripts and reports under:

`code/evaluation/`

These files document the evaluation workflow and usage reporting.

## Design Approach

The system follows an evidence-aware decision approach.

When sufficient supporting evidence is unavailable, the application avoids making unsupported campaign allocation decisions and records the need for additional evidence.

## Challenge Information

- Event: HackerRank Orchestrate December 2026
- Challenge: Are the Campaigns Working?
- Project: Campaign Decision Agent
- Category: Developer Workflow / Campaign Decision Automation

## Future Enhancements

- Interactive web dashboard.
- Advanced campaign analytics and visualizations.
- Integration with AI-powered analysis.
- Automated reporting and monitoring.
- Expanded campaign optimization capabilities.

## Author

**Shruthi**

GitHub: [Sruthi007916](https://github.com/Sruthi007916)

---

Developed as a hackathon project for the HackerRank Orchestrate December 2026 challenge.
