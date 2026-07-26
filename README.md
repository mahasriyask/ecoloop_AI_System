# Eco-Loop Building Agents

An intelligent, autonomous building energy management system (BEMS) leveraging EnergyPlus simulation, open-source Large Language Models (LLM), Model Context Protocol (MCP), and closed-loop control to optimize building thermal comfort and energy efficiency.

---

## Architecture Overview

The system processes building energy dynamics through an end-to-end closed-loop pipeline:

```
EnergyPlus Simulator
       │
       ▼
Simulation Wrapper
       │
       ▼
Output Parser
       │
       ▼
MCP Server
       │
       ▼
LLM Reasoning Engine
       │
       ▼
Decision Engine
       │
       ▼
Building Controller
       │
       ▼
Streamlit Dashboard
```

### Data & Control Flow
1. **EnergyPlus Simulator**: Runs thermal and energy simulation steps for specified building models (IDF) and weather files (EPW).
2. **Simulation Wrapper**: Programmatically manages EnergyPlus runs and exposes state queries.
3. **Output Parser**: Converts simulation outputs (`.eso`, `.csv`, `.sql`) into structured data frames and metrics.
4. **MCP Server**: Implements Model Context Protocol tools exposing parsed building states and available control actions.
5. **LLM Reasoning**: Evaluates building energy efficiency, occupant comfort constraints, and weather forecasts to generate control reasoning.
6. **Decision Engine**: Validates safety constraints and translates LLM recommendations into deterministic HVAC setpoint commands.
7. **Building Controller**: Applies closed-loop control actions back to the building simulation / physical HVAC systems.
8. **Dashboard**: Renders real-time telemetry, thermal comfort indices (PMV/PPD), energy metrics, and LLM reasoning logs.

---

## Directory Structure

```
honeywell/
├── building/         # Building envelope, zone models, and state representations
├── config/           # Project configuration files, weather data, and IDF models
├── controller/       # Closed-loop building HVAC controller implementation
├── dashboard/        # Interactive Streamlit Web UI dashboard
├── evaluation/       # Performance evaluation (Energy kWh, PMV/PPD, Carbon)
├── llm/              # Open-source LLM client & reasoning agent implementation
├── logs/             # System execution log outputs (.gitkeep tracked)
├── mcp/              # Model Context Protocol (MCP) server & tool interface
├── outputs/          # Simulation run outputs & parsed metrics (.gitkeep tracked)
├── prompts/          # System prompts, templates, and JSON schemas for LLM
├── reports/          # Generated optimization reports and analytics (.gitkeep)
├── simulator/        # EnergyPlus simulator wrapper and output parsers
├── tests/            # System unit and integration test suite
├── utils/            # Shared utilities (logger, helpers)
├── .gitignore        # Git ignore rules for Python artifacts & outputs
├── config.py         # Centralized configuration management with pathlib
├── main.py           # Application entrypoint (Module 1 Software Foundation)
├── README.md         # Comprehensive project documentation
└── requirements.txt  # Project dependencies
```

---

## Project Modules Roadmap

| Module | Status | Description |
| :--- | :--- | :--- |
| **Module 1: Software Foundation** | **Completed** | Clean project skeleton, central configuration, logging, folder layout, type hints. |
| **Module 2: EnergyPlus Simulator** | **Completed** | Python wrapper for EnergyPlus execution and output parser for `.eso` / `.csv` files. |
| **Module 3: MCP Server** | **Completed** | Model Context Protocol server exposing building state queries and HVAC control tools. |
| **Module 4: LLM Reasoning** | **Completed** | Open-source LLM integration for contextual building energy optimization reasoning. |
| **Module 5: Decision & Control** | **Completed** | Closed-loop controller translating reasoning into verified HVAC setpoints. |
| **Module 6: Streamlit Dashboard** | **Completed** | Real-time monitoring UI for energy consumption, thermal comfort, and controller status. |

---

## Getting Started

### Prerequisites
- Python 3.9 or higher

### Installation & Setup

1. **Clone or navigate to the project directory**:
   ```bash
   cd eco-loop-building-agents
   ```

2. **Create and activate a virtual environment (optional but recommended)**:
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On Linux/macOS:
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run Module 1 Foundation**:
   ```bash
   python main.py
   ```
   **Output**:
   ```
   Eco-Loop Building Agents initialized successfully.
   ```

5. **Run Tests**:
   ```bash
   pytest
   ```

---

## Coding Standards

- **SOLID Principles**: Single responsibility modules, loose coupling, and dependency inversion.
- **Python Type Hints**: Explicit static type hints on all functions and classes.
- **Docstrings**: Google/Sphinx style docstrings for classes, methods, and functions.
- **Zero Hardcoded Paths**: Dynamic path resolution using `pathlib.Path`.
- **Logging**: Centralized structured logging outputting to stdout and `logs/eco_loop.log`.
