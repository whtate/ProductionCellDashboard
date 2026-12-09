# Tag Reference

All tags are **memory tags** in the `[default]` tag provider under the `ProductionCell` folder. There are no OPC, PLC or
device connections; values are produced by the Gateway timer script (`ProductionCellTimer`) and the operator buttons.
This table is generated from [`gateway-resources/tags/ProductionCell_tags.json`](../gateway-resources/tags/ProductionCell_tags.json).

Total: **61 tags** in 10 folders, 7 with alarms and 2 with history.

Columns: **Sim** = written by the timer script each cycle · **Views** = Perspective views that reference the tag (bindings or button scripts).

## AGV

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `Charging` | Boolean | `False` | yes | OperatorHMI |  |
| `MissionCount` | Int4 | `0` | yes | OperatorHMI |  |
| `MissionStep` | (default) | `0` | yes | OperatorHMI |  |
| `VehicleBattery` | Float4 | `100.0` | yes | OperatorHMI |  |
| `VehicleDestination` | String | `NONE` |  |  |  |
| `VehicleFault` | Boolean | `False` |  | OperatorHMI | Alarm *AGV Fault* (High, = true) |
| `VehicleLoadStatus` | String | `EMPTY` | yes | OperatorHMI |  |
| `VehicleLocation` | String | `STAGING` | yes | OperatorHMI |  |
| `VehicleState` | String | `IDLE` | yes | OperatorHMI |  |

## Control

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `AutoMode` | Boolean | `True` |  |  |  |
| `MaintenanceMode` | Boolean | `False` |  |  |  |
| `ResetFaultCommand` | Boolean | `False` |  |  |  |
| `ResetProductionCommand` | Boolean | `False` |  |  |  |
| `SimulationEnabled` | Boolean | `True` |  |  |  |
| `StartCommand` | Boolean | `False` |  | OperatorHMI |  |
| `StopCommand` | Boolean | `False` |  | OperatorHMI |  |

## Downtime

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `DowntimeActive` | Boolean | `False` |  |  |  |
| `DowntimeReason` | String | `NONE` |  |  |  |
| `DowntimeStart` | DateTime | `0` |  |  |  |

## Equipment

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `ConveyorRunning` | Boolean | `False` | yes | OperatorHMI |  |
| `InspectionStationRunning` | Boolean | `False` | yes | OperatorHMI |  |
| `MachineFaulted` | Boolean | `False` |  | OperatorHMI | Alarm *Machine Fault* (High, = true) |
| `MachineRunning` | Boolean | `False` |  | OperatorHMI |  |
| `SystemHealthy` | Boolean | `True` | yes | OperatorHMI |  |

## Inventory

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `FinishedGoodsCapacity` | Int4 | `1000` |  |  |  |
| `FinishedGoodsInventory` | Int4 | `0` | yes | OperatorHMI |  |
| `InventoryCapacity` | Int4 | `1000` |  |  |  |
| `InventoryFullWarning` | Boolean | `False` | yes | OperatorHMI | Alarm *Finished Goods Inventory Full* (Medium, = true) |
| `LowMaterialWarning` | Boolean | `False` | yes | OperatorHMI |  |
| `RawMaterialCapacity` | Int4 | `1000` |  |  |  |
| `RawMaterialInventory` | Int4 | `1000` | yes | OperatorHMI | Alarm *Low Raw Material* (Medium, < 100) |
| `RejectCapacity` | Int4 | `250` |  |  |  |
| `RejectInventory` | Int4 | `0` | yes | OperatorHMI |  |

## Maintenance

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `CyclesSinceMaintenance` | Int4 | `0` | yes | Maintenance, OperatorHMI |  |
| `MaintenanceDue` | Boolean | `False` | yes | Maintenance | Alarm *Preventative Maintenance Due* (Medium, = true) |
| `MaintenanceThreshold` | Int4 | `1000` |  | Maintenance |  |
| `RecentFaultCount` | Int4 | `0` |  | Maintenance, OperatorHMI |  |
| `RuntimeHours` | Float4 | `0.0` | yes | Maintenance |  |

## Metrics

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `Availability` | Float4 | `100.0` | yes | OperatorHMI |  |
| `DowntimeMinutes` | Float4 | `0.0` |  | OperatorHMI |  |
| `OEE` | Float4 | `0.0` | yes | OperatorHMI |  |
| `Performance` | Float4 | `0.0` | yes | OperatorHMI |  |
| `Quality` | Float4 | `100.0` | yes | OperatorHMI |  |

## Process

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `CycleTime` | Float4 | `4.0` | yes | OperatorHMI |  |
| `MotorSpeed` | Int4 | `0` | yes | OperatorHMI |  |
| `ProcessPressure` | Float4 | `35.0` | yes | OperatorHMI |  |
| `ProcessTemperature` | Float4 | `72.5` | yes | OperatorHMI, Trends | Alarm *High Process Temperature* (High, > 90); History → `ProductionCellHistorian` (deadband 0.1) |
| `TargetCycleTime` | Float4 | `4.0` |  | OperatorHMI |  |
| `TemperatureSetpoint` | Float4 | `85.0` |  | OperatorHMI, Trends | History → `ProductionCellHistorian` (deadband 0.1) |

## Production

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `CurrentShift` | String | `DAY` |  |  |  |
| `GoodParts` | Int4 | `0` | yes | OperatorHMI |  |
| `ProductionRate` | Float4 | `0.0` | yes | OperatorHMI |  |
| `RejectedParts` | Int4 | `0` | yes | OperatorHMI |  |
| `ShiftTarget` | Int4 | `800` |  |  |  |
| `TargetRate` | Float4 | `900.0` |  | OperatorHMI |  |
| `TotalParts` | Int4 | `0` | yes | OperatorHMI |  |

## Quality

| Tag | Type | Default | Sim | Views | Alarm / History |
|---|---|---|---|---|---|
| `CycleTimeOutOfRange` | Boolean | `False` | yes |  |  |
| `DefectRate` | Float4 | `0.0` | yes | OperatorHMI | Alarm *High Defect Rate* (High, > 5) |
| `FirstPassYield` | Float4 | `100.0` | yes | OperatorHMI |  |
| `RejectReason` | String | `NONE` | yes | OperatorHMI |  |
| `TemperatureOutOfRange` | Boolean | `False` | yes |  |  |

## Defined but not currently used

These 13 tags exist in the tag export but are not referenced by any Perspective view or by the timer script:
`AGV/VehicleDestination`, `Control/ResetFaultCommand`, `Control/AutoMode`, `Control/ResetProductionCommand`,
`Control/MaintenanceMode`, `Downtime/DowntimeStart`, `Downtime/DowntimeReason`, `Downtime/DowntimeActive`,
`Inventory/RawMaterialCapacity`, `Inventory/InventoryCapacity`, `Inventory/RejectCapacity`, `Production/CurrentShift`,
`Production/ShiftTarget`. (`Metrics/DowntimeMinutes` is only reset by the *Reset Production* button.)
