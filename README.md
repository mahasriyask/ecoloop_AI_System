# Eco-Loop Building AI

**Eco-Loop Building AI** is an autonomous, closed-loop Building Energy Management System (BEMS) that combines **EnergyPlus**, **Large Language Models (Qwen 2.5 / Llama 3.1)**, and the **Model Context Protocol (MCP)** to optimize building energy consumption while maintaining occupant thermal comfort.

The system continuously monitors building conditions, reasons about the current operating state, applies validated control actions to the building model, and evaluates the impact of those decisions through repeated EnergyPlus simulations.

---

# Key Features

* **Autonomous Closed-Loop Optimization**

  * Continuously monitors building performance, generates control decisions using an LLM, applies validated actions, and evaluates results through EnergyPlus simulations.

* **Safe Simulation Environment**

  * Baseline building models remain unchanged throughout execution. Every optimization cycle operates on isolated working copies of the building model.

* **Model Context Protocol (MCP) Integration**

  * Exposes building telemetry and control actions as standardized tools, enabling seamless interaction between the reasoning engine and the simulation environment.

* **Interactive Monitoring Dashboard**

  * Provides real-time visualization of building performance, including indoor and outdoor temperature, energy consumption, thermal comfort (PMV), optimization history, and AI decisions.

* **Decision Audit Trail**

  * Records every optimization cycle, including building state, AI decisions, execution plans, and simulation results, in structured JSON and CSV formats for complete traceability.

* **Scenario-Based Evaluation**

  * Supports predefined weather and operating scenarios such as cold winter, hot summer, and high internal heat gain to evaluate controller performance under different conditions.

---

# System Architecture

```text
                        +-------------------------------+
                        |     EnergyPlus Simulator      |
                        +---------------+---------------+
                                        |
                                        v
                        +-------------------------------+
                        | Telemetry & Output Parser     |
                        +---------------+---------------+
                                        |
                                        v
                        +-------------------------------+
                        |        MCP Server             |
                        +---------------+---------------+
                                        |
                                        v
                        +-------------------------------+
                        |     LLM Reasoning Engine      |
                        |   (Qwen 2.5 / Llama 3.1)      |
                        +---------------+---------------+
                                        |
                                        v
                        +-------------------------------+
                        | Decision Validation & Control |
                        +---------------+---------------+
                                        |
                +-----------------------+-----------------------+
                |                       |                       |
                v                       v                       v
      +----------------+      +--------------------+    +--------------------+
      | Audit Logging  |      | IDF Model Updates  |    | Streamlit Dashboard|
      +----------------+      +--------------------+    +--------------------+
```

---

# Workflow

### 1. Building Simulation

EnergyPlus simulates the building using the selected building model and weather file, generating detailed performance data including energy consumption, temperatures, occupancy, and thermal comfort metrics.

### 2. Data Extraction

The simulation output is parsed to extract key building metrics such as:

* Indoor temperature
* Outdoor temperature
* Energy consumption
* PMV (Predicted Mean Vote)
* Occupancy
* HVAC operating conditions

These metrics are converted into a structured `BuildingState` object.

### 3. AI-Based Reasoning

The LLM analyzes the current building state together with engineering summaries, historical optimization cycles, occupancy information, and environmental conditions to determine the most appropriate control actions.

Typical decisions include:

* Adjust cooling setpoint
* Modify heating setpoint
* Control ventilation
* Adjust fan operation
* Optimize lighting schedules

### 4. Validation and Execution

Before execution, every AI-generated action passes through multiple validation layers to ensure:

* Engineering constraints
* Safety limits
* Building policies
* Device operating limits

Validated actions are then applied to a working copy of the EnergyPlus IDF model.

### 5. Simulation and Evaluation

The updated building model is simulated again in EnergyPlus.

The system compares the new simulation against previous results to evaluate:

* Energy savings
* Thermal comfort
* Occupant conditions
* Overall optimization effectiveness

### 6. Logging and Visualization

Every optimization cycle is recorded in structured audit logs and displayed through the Streamlit dashboard, providing complete visibility into AI decisions and building performance over time.

---

# Getting Started

## Prerequisites

* Python 3.9 or later
* EnergyPlus 26.1
* Groq API (Llama 3.1) or a self-hosted OpenAI-compatible API for Qwen/Llama models

## Installation

```bash
# Clone the repository
cd eco-loops/ecoloop_AI_System

# Create a virtual environment
python -m venv .venv

# Activate the environment

# Windows
.venv\Scripts\activate

# Linux/macOS
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

# Running the System

## Start the Autonomous Optimization System

```bash
python main.py
```

This launches the complete closed-loop optimization workflow.

---

## Run Scenario-Based Simulations

List available scenarios:

```bash
python run_scenario.py --list
```

Run predefined scenarios:

```bash
python run_scenario.py --scenario hot_summer

python run_scenario.py --scenario cold_winter

python run_scenario.py --scenario high_heat_gain
```

Run a custom weather scenario:

```bash
python run_scenario.py --scenario custom --epw /path/to/weather.epw
```

---

## Launch the Dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard provides live insights into:

* Building performance
* Energy consumption
* Thermal comfort
* Optimization cycles
* AI decisions
* System health

---

## Test the MCP Server

```bash
python test_mcp_manual.py
```

---

# Project Structure

```text
ecoloop_AI_System/
│
├── audit/               # Audit logging and replay utilities
├── building/            # Baseline and optimized EnergyPlus models
├── config/              # Configuration and application settings
├── controller/          # Building controller and IDF editor
├── dashboard/           # Streamlit dashboard
├── evaluation/          # Performance evaluation and metrics
├── llm/                 # LLM integration, prompts, reasoning engine
├── logs/                # System and audit logs
├── mcp/                 # Model Context Protocol server and tools
├── orchestrator/        # Autonomous optimization workflow
├── outputs/             # EnergyPlus simulation outputs
├── simulator/           # EnergyPlus wrapper and output parsers
├── tests/               # Unit and integration tests
│
├── main.py              # Autonomous optimization entry point
├── run_scenario.py      # Scenario execution utility
└── test_mcp_manual.py   # MCP testing utility
```

---

# Technology Stack

| Component            | Technology                        |
| -------------------- | --------------------------------- |
| Programming Language | Python                            |
| Building Simulation  | EnergyPlus 26.1                   |
| Large Language Model | Llama 3.1 / Qwen 2.5              |
| AI API               | Groq API or OpenAI-compatible API |
| Communication Layer  | Model Context Protocol (MCP)      |
| Dashboard            | Streamlit                         |
| Visualization        | Plotly                            |
| Data Processing      | Pandas                            |
| Testing              | Pytest                            |

---

# Design Principles

The system is designed around a closed-loop autonomous optimization architecture that combines physics-based building simulation with AI-driven decision making.

Key design principles include:

* Baseline building models remain immutable.
* Every optimization cycle operates on isolated working copies.
* AI decisions are validated before execution.
* Every optimization step is fully auditable.
* Components are modular, reusable, and independently testable.
* The architecture follows clean software engineering practices, enabling future integration with real Building Management Systems (BMS) beyond simulation environments.
