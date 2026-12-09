# Architecture

## Data flow

```mermaid
flowchart LR
    subgraph GW["Ignition 8.3 Gateway"]
        TMR["Gateway timer script<br/>ProductionCellTimer<br/>(fixed delay 2 s)"]
        TAGS[("Memory tags<br/>[default]ProductionCell<br/>61 tags, 10 folders")]
        HIST[("Core Historian<br/>ProductionCellHistorian")]
        ALM["Tag alarms (7)<br/>Gateway alarming"]
    end
    subgraph PSP["Perspective session"]
        NAV["Navigation dock"]
        HMI["OperatorHMI"]
        TR["Trends"]
        AL["Alarms"]
        MT["Maintenance"]
    end
    TMR -- "readBlocking / writeBlocking" --> TAGS
    TAGS -- "tag + expression bindings" --> HMI
    TAGS -- "tag + expression bindings" --> MT
    TAGS -- "ProcessTemperature,<br/>TemperatureSetpoint" --> HIST
    HIST -- "tag-history binding<br/>(last 15 min)" --> TR
    TAGS --> ALM
    ALM -- "Alarm Status Table" --> AL
    HMI -- "button scripts<br/>(writeBlocking)" --> TAGS
    MT -- "Complete Maintenance<br/>(writeBlocking)" --> TAGS
    NAV --- HMI & TR & AL & MT
```

There is no PLC, OPC UA device or database connection. The production cell is simulated entirely inside the Gateway:
a timer script reads the current tag values, advances the simulation by one step and writes the results back.

## Simulation logic (`ignition/timer/ProductionCellTimer/handleTimerEvent.py`)

Each run (every 2 s, fixed delay, shared thread):

1. **Read** 24 tags in one `system.tag.readBlocking` call.
2. **Process conditions.** If `Control/SimulationEnabled`, process temperature moves 10% toward the setpoint plus
   random noise of ±0.4; pressure is 35 ± 1.5. `TemperatureOutOfRange` is set when the temperature is more than 5° from
   the setpoint.
3. **Production.** A part is produced only when the simulation is enabled, the machine is running and not faulted, raw
   material is available and the AGV is not faulted. Each part:
   - consumes one unit of raw material
   - randomizes the cycle time around `TargetCycleTime` (−0.4 to +0.7 s) and the motor speed around 1200 RPM
   - is rejected with 3% probability, with a random reject reason (temperature, dimension, surface defect, inspection
     failure)
   - increments the maintenance cycle counter and the runtime hours
4. **Quality.** Defect rate = rejected / total; first-pass yield = good / total.
5. **OEE** = availability × performance × quality.
   - Availability is 100% while producing and 0% otherwise.
   - Performance = target cycle time / actual cycle time, capped at 100%.
   - Quality = 100 − defect rate.
6. **Inventory warnings.** Low raw material at ≤ 100 units; finished goods full at capacity.
7. **Maintenance.** `MaintenanceDue` once `CyclesSinceMaintenance` ≥ `MaintenanceThreshold`.
8. **AGV mission state machine.** `MissionStep` follows this sequence:

   | Step | State | Location | Load |
   |---|---|---|---|
   | 0 | IDLE | STAGING | EMPTY |
   | 1 | DELIVERING | FINISHED GOODS | EMPTY |
   | 2 | DELIVERING | FINISHED GOODS | LOADED |
   | 3 | DELIVERING | WAREHOUSE | LOADED |
   | 4 | RETURNING | EN ROUTE | EMPTY |
   | 5 | IDLE | STAGING | EMPTY |

   - Step 1 begins once 20 finished goods are waiting.
   - Step 3 removes up to 20 units from finished-goods inventory.
   - Step 5 increments `MissionCount` and returns to step 0.
   - Each moving step uses 1% battery. Below 20% battery (only at step 0), the AGV goes to the charging station and
     charges 5% per cycle until it reaches 90%.
   - `VehicleFault` overrides all of the above with the FAULT state.
9. **System health** = no machine fault, no AGV fault, temperature in range, and no maintenance due.
10. **Write** 35 tags in one `system.tag.writeBlocking` call, and log a one-line summary to the
    `ProductionCellSimulation` logger.

## Perspective structure

| Page URL | View | Purpose |
|---|---|---|
| `/OperatorHMI` | `OperatorHMI` | Equipment status, operator controls, process conditions, production and KPI cards, inventory, AGV status, active-alarm count |
| `/Trends` | `Trends` | Time-series chart of process temperature vs setpoint (last 15 minutes) |
| `/alarms` | `Alarms` | Alarm Status Table component |
| `/Maintenance` | `Maintenance` | Runtime hours, cycles since maintenance, threshold, recent fault count, status, interval-used progress bar, *Complete Maintenance* button |

All four pages share a fixed left dock with the `Navigation` view, which holds four navigation buttons. The project
does not configure a `/` route.

### Bindings and styling

- **Display values** use tag bindings, mostly with expression transforms for units and formatting, such as
  `numberFormat(...)` and `"... RPM"`.
- **State colors** come from expression-driven style classes:
  - `Status/*` (running, stopped, ok, fault)
  - `KPI/Good|Warning|Bad`
    - Production rate is compared with the `TargetRate` tag.
    - OEE: ≥ 85 is good, ≥ 70 is warning.
    - Defect rate: ≤ 2% is good, ≤ 5% is warning.
  - `AGV/*` (state, battery band, load)
  - `Maintenance/Due|Normal`
  - `Alarms/Active|Normal`
- **Active alarm count** is bound to the system tag `[System]Gateway/Alarming/Active and Unacked`.

### Operator actions (tag writes)

| Button | View | Effect |
|---|---|---|
| Start Line | OperatorHMI | `StartCommand`, `MachineRunning`, `ConveyorRunning`, `InspectionStationRunning` and `SystemHealthy` set true; `StopCommand` and `MachineFaulted` set false |
| Stop Line | OperatorHMI | `StopCommand` true; `StartCommand`, machine, conveyor and inspection set false |
| Reset Faults | OperatorHMI | `MachineFaulted` and `AGV/VehicleFault` set false |
| Reset Production | OperatorHMI | Counters, quality, OEE, inventory (raw material back to 1000), AGV and maintenance counters reset to initial values |
| Complete Maintenance | Maintenance | `CyclesSinceMaintenance` = 0, `MaintenanceDue` = false, `RecentFaultCount` = 0 |

## Alarms

Seven tag alarms are configured on the memory tags. All use the display path `Production Cell / <area>`:

| Alarm | Tag | Condition | Priority |
|---|---|---|---|
| Machine Fault | `Equipment/MachineFaulted` | = true | High |
| AGV Fault | `AGV/VehicleFault` | = true | High |
| High Process Temperature | `Process/ProcessTemperature` | > 90 | High |
| High Defect Rate | `Quality/DefectRate` | > 5 | High |
| Low Raw Material | `Inventory/RawMaterialInventory` | < 100 | Medium |
| Finished Goods Inventory Full | `Inventory/InventoryFullWarning` | = true | Medium |
| Preventative Maintenance Due | `Maintenance/MaintenanceDue` | = true | Medium |

## Other project resources

- `com.inductiveautomation.vision/`: the default empty Vision `Main` window and client-tag folder that Ignition creates
  with a new project. Vision is not used by the dashboard.
- `ignition/global-props`: project-level properties, stored by Ignition in binary form.
