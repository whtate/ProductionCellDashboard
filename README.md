# Production Cell Dashboard

An Ignition 8.3 Perspective SCADA/HMI project for monitoring a simulated automated manufacturing cell. It covers machine
and line status, process conditions, production and quality counts, OEE, inventory flow, an AGV material-handling
mission, alarms, historical trends and preventive maintenance.

The equipment is simulated: a Gateway timer script drives a set of memory tags, so the project runs on any Ignition
8.3 Gateway without PLCs or field devices.

![Operator HMI](screenshots/operator-hmi.png)

## Overview

The project models a single production cell made up of a machine, a conveyor, an inspection station and an AGV that
moves finished goods to a warehouse. A Gateway timer script advances the cell every 2 seconds. On each cycle it:
- produces and inspects parts
- consumes raw material
- calculates quality and OEE metrics
- runs the AGV delivery state machine
- tracks maintenance intervals

Perspective views bind to the resulting tags. Tag alarms and the historian provide alarming and trend history.

## Key features

- **Operator HMI.**
  - Equipment status for machine, conveyor, inspection station and system health.
  - Process conditions: temperature, setpoint, motor speed, cycle time, pressure.
  - Production counts.
  - Color-coded KPI cards for production rate, defect rate and OEE.
  - Inventory levels and AGV status (state, location, battery, load, fault).
- **Operator controls.** Start Line, Stop Line, Reset Faults and Reset Production, implemented as button scripts that
  write to tags.
- **Alarming.** Seven tag alarms (machine fault, AGV fault, high temperature, high defect rate, low raw material,
  finished goods full, maintenance due) shown in a Perspective Alarm Status Table. The HMI header shows a live count of
  active, unacknowledged alarms.
- **Historical trends.** A time-series chart of process temperature against setpoint over the last 15 minutes,
  read from a Core Historian provider.
- **Preventive maintenance.**
  - Shows runtime hours, cycles since maintenance against a threshold, and recent fault count.
  - A progress bar shows how much of the maintenance interval has been used.
  - A *Complete Maintenance* action resets the counter.
- **Simulation logic** in Jython:
  - part production with a 3% random reject rate and reject reasons
  - defect rate, first-pass yield and OEE (availability × performance × quality)
  - low-material and inventory-full warnings
  - a six-step AGV mission state machine with battery drain and charging
- **Consistent visual language.** Reusable Perspective style classes for status, KPI, AGV, alarm and maintenance states,
  selected by expression bindings.

## Screenshots

| Historical Trends | Alarms |
|---|---|
| ![Historical trends](screenshots/historical-trends.png) | ![Alarm status table](screenshots/alarms.png) |

| Maintenance | |
|---|---|
| ![Maintenance overview](screenshots/maintenance.png) | |

Screenshots were captured from the running project on a local Ignition 8.3 Gateway at 1920×1080.

## Technologies

- Ignition 8.3 (built on 8.3.7): Perspective module, Gateway timer scripts, memory tags, tag alarms, Core Historian
- Jython (Ignition scripting): `system.tag.readBlocking` / `writeBlocking`, `system.util.getLogger`
- Perspective components:
  - Flex containers, labels and buttons
  - Progress bar
  - Time Series Chart
  - Alarm Status Table
  - Docked navigation
- Ignition expression language for bindings and transforms

## System architecture

```mermaid
flowchart LR
    subgraph GW["Ignition 8.3 Gateway"]
        TMR["Gateway timer script<br/>ProductionCellTimer (2 s)"]
        TAGS[("Memory tags<br/>[default]ProductionCell")]
        HIST[("Core Historian<br/>ProductionCellHistorian")]
        ALM["Tag alarms"]
    end
    subgraph PSP["Perspective session"]
        HMI["Operator HMI"]
        TR["Trends"]
        AL["Alarms"]
        MT["Maintenance"]
    end
    TMR -- "read / write" --> TAGS
    TAGS -- "bindings" --> HMI & MT
    TAGS -- "history" --> HIST -- "tag-history binding" --> TR
    TAGS --> ALM -- "Alarm Status Table" --> AL
    HMI & MT -- "button scripts" --> TAGS
```

| Layer | Implementation |
|---|---|
| Data source | 61 memory tags in 10 folders: Control, Equipment, Process, Production, Quality, Metrics, Inventory, AGV, Maintenance, Downtime |
| Logic | Gateway timer script `ProductionCellTimer`: 2 s fixed delay; reads 24 tags and writes 35 per cycle |
| History | Core Historian `ProductionCellHistorian`, logging process temperature and setpoint |
| Alarming | 7 tag alarms in two priorities (High, Medium), with display paths per area |
| Visualization | 5 Perspective views, 4 page routes sharing a docked navigation view, 21 style classes |

Details of the simulation, bindings, operator actions and alarms are in [docs/architecture.md](docs/architecture.md).
Every tag is listed in [docs/tag-reference.md](docs/tag-reference.md).

## Perspective visualization and navigation

| Page | View | Content |
|---|---|---|
| `/OperatorHMI` | OperatorHMI | Main operator screen: status, controls, process values, KPIs, inventory, AGV |
| `/Trends` | Trends | 15-minute temperature vs setpoint trend |
| `/alarms` | Alarms | Alarm Status Table |
| `/Maintenance` | Maintenance | Maintenance counters, status and interval progress |

A fixed left dock holds the `Navigation` view (Overview, Historical Trends, Alarms, Maintenance) on every page.
Status indicators change style class through expression transforms, for example running or stopped, fault or ok,
KPI good, warning or bad, and the AGV battery band. Colors are therefore defined once and reused across views.

## Industrial automation and SCADA concepts demonstrated

- Tag-based architecture: organized tag folders that separate control, equipment state, process values and KPIs
- HMI design: grouped equipment status, process values with engineering units, color-coded state and KPI indication
- Operator commands written to tags from the HMI
- OEE calculation from availability, performance and quality
- Quality tracking: defect rate, first-pass yield, reject reasons
- Alarm configuration, with setpoint and boolean alarms, priorities and display paths, plus an operator alarm view
- Tag historian configuration and historical trending
- Material flow and inventory monitoring with threshold warnings
- AGV logistics modeled as a state machine: mission steps, battery management, charging
- Condition-based preventive maintenance tracking
- Process simulation for developing and testing an HMI without hardware

## Repository structure

```
ProductionCellDashboard/
├── ignition-project/
│   └── ProductionCellDashboard/          # Ignition project, unchanged from the Gateway's data/projects folder
│       ├── project.json
│       ├── com.inductiveautomation.perspective/
│       │   ├── views/                    # OperatorHMI, Trends, Alarms, Maintenance, Navigation
│       │   ├── style-classes/            # Status, KPI, AGV, Alarms, Maintenance
│       │   ├── page-config/              # Page routes and docked navigation
│       │   └── session-props/
│       ├── com.inductiveautomation.vision/   # Default empty Vision resources (not used)
│       └── ignition/
│           ├── timer/ProductionCellTimer/    # Simulation script (handleTimerEvent.py)
│           └── global-props/
├── gateway-resources/
│   ├── tags/ProductionCell_tags.json     # Tag export for the [default] provider
│   └── historian/ProductionCellHistorian/  # Core Historian provider settings
├── docs/
│   ├── architecture.md                   # Simulation logic, bindings, operator actions, alarms
│   ├── gateway-setup.md                  # Import and configuration steps
│   └── tag-reference.md                  # All 61 tags
├── screenshots/
├── .gitignore
└── README.md
```

## Installation (Ignition 8.3)

Summary below; full steps in [docs/gateway-setup.md](docs/gateway-setup.md).

1. **Project.** Zip the contents of `ignition-project/ProductionCellDashboard/` and import the zip on the Gateway's
   **Projects** page.
2. **Historian.** Create a Core Historian provider named `ProductionCellHistorian`.
3. **Tags.** In the Designer Tag Browser, import `gateway-resources/tags/ProductionCell_tags.json` into the `default`
   provider.
4. **Trend binding.** In the `Trends` view, replace the Gateway name `Ignition-Will` in the two historical tag paths
   with your Gateway's system name.
5. **Run.** Open `http://<gateway>:8088/data/perspective/client/ProductionCellDashboard/OperatorHMI` and press
   **Start Line**.

## Requirements and dependencies

- Ignition 8.3 Gateway with the **Perspective** module and the **Historian** module (Core Historian).
- A Perspective license, or trial mode (2-hour sessions).
- Gateway-level resources from `gateway-resources/`: the tags and the historian provider.
- No PLC, OPC UA device, database connection or third-party module.

## Skills demonstrated

- Ignition Perspective HMI development: views, flex layouts, docked navigation, page configuration
- Tag binding and expression binding, including transforms and dynamic style classes
- Gateway scripting in Jython: batched tag reads and writes, state machines, logging
- Tag modeling, alarm configuration and historian setup
- Manufacturing KPIs (OEE, first-pass yield, defect rate) and their calculation
- Packaging an Ignition project and its Gateway dependencies so it can be reproduced from source control

## Limitations

- All process data is simulated; no physical equipment or PLC is connected.
- The trend binding contains the original Gateway's system name and must be edited on another Gateway (see step 4).
- Thirteen tags are defined for future use but are not yet referenced, including the `Downtime` folder and shift
  targets. They are listed in [docs/tag-reference.md](docs/tag-reference.md).
- Operator buttons write directly to memory tags. There is no confirmation dialog or role-based security on them.
