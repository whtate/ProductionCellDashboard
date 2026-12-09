# Gateway Setup and Import (Ignition 8.3)

The Perspective project depends on resources that live at the **Gateway** level rather than inside the project. All
three are included in this repository, so the dashboard can be reproduced on a clean Gateway.

| Dependency | Repository location | Used by |
|---|---|---|
| Project `ProductionCellDashboard` | `ignition-project/ProductionCellDashboard/` | Everything |
| Memory tags `[default]ProductionCell` (61 tags, 7 alarms) | `gateway-resources/tags/ProductionCell_tags.json` | Timer script, all views, alarms |
| Core Historian provider `ProductionCellHistorian` | `gateway-resources/historian/ProductionCellHistorian/` | Tag history on 2 tags; Trends view |

No database connection, OPC UA device, PLC driver or user source beyond the Gateway defaults is required.

## Requirements

- Ignition **8.3**. The project was built on 8.3.7.
- Modules:
  - **Perspective**, for all views.
  - The **Historian** module that provides the Core Historian, for the Trends view only.
- A Perspective license, or the Gateway's trial mode. Trial mode runs Perspective sessions for 2 hours at a time.
  Restart the trial from the Gateway web interface.

The project also contains the default empty Vision resources that Ignition creates with a new project. Vision is not
used, and the Vision module is not needed.

## 1. Import the project

1. Create a zip whose **root** contains `project.json` and the `com.inductiveautomation.*` and `ignition` folders,
   that is, the *contents* of `ignition-project/ProductionCellDashboard/`. From PowerShell:
   ```powershell
   Compress-Archive -Path .\ignition-project\ProductionCellDashboard\* -DestinationPath .\ProductionCellDashboard.zip
   ```
2. In the Gateway web interface, open **Projects** and import the zip as `ProductionCellDashboard`.

## 2. Create the historian provider

Create a **Core Historian** provider named exactly `ProductionCellHistorian`. The two historized tags reference this
name. The original settings are in `gateway-resources/historian/ProductionCellHistorian/config.json`:
- monthly partitions
- pruning after 6 months
- no data deduplication

## 3. Import the tags

1. Open the project in the Designer.
2. In the **Tag Browser**, select the `default` provider's root.
3. Import `gateway-resources/tags/ProductionCell_tags.json`. This creates the `ProductionCell` folder.

The file combines the per-folder `tags.json` resources from the original Gateway's tag provider into Ignition's
standard tag-export structure. The tag definitions themselves are unchanged. Import the tags *after* creating the
historian, so their history provider reference resolves.

## 4. Point the trend at your Gateway

The Trends chart uses a `tag-history` binding with fully qualified historical paths that include the original
Gateway's system name:

```
[ProductionCellHistorian/Ignition-Will:default]ProductionCell/Process/ProcessTemperature
[ProductionCellHistorian/Ignition-Will:default]ProductionCell/Process/TemperatureSetpoint
```

On a different Gateway:
1. Open the `Trends` view.
2. Edit the binding on `TimeSeriesChart.props.series[0].data`.
3. Replace `Ignition-Will` with your Gateway's system name, or re-select the two tags in the binding editor.

The rest of the project uses `[default]` paths and needs no changes.

## 5. Run it

- The Gateway timer script `ProductionCellTimer` starts with the project and runs every 2 s.
- Open `http://<gateway>:8088/data/perspective/client/ProductionCellDashboard/OperatorHMI`.
- Press **Start Line** to begin production.

The trend fills over the following minutes, and the AGV starts its first delivery once 20 finished goods are waiting.
