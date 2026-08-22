def handleTimerEvent():
	import random

	base = "[default]ProductionCell"

	paths = {
		# Control
		"simulationEnabled": base + "/Control/SimulationEnabled",

		# Equipment
		"running": base + "/Equipment/MachineRunning",
		"faulted": base + "/Equipment/MachineFaulted",
		"conveyorRunning": base + "/Equipment/ConveyorRunning",
		"inspectionRunning": base + "/Equipment/InspectionStationRunning",
		"systemHealthy": base + "/Equipment/SystemHealthy",

		# Process
		"temperature": base + "/Process/ProcessTemperature",
		"setpoint": base + "/Process/TemperatureSetpoint",
		"motorSpeed": base + "/Process/MotorSpeed",
		"cycleTime": base + "/Process/CycleTime",
		"targetCycleTime": base + "/Process/TargetCycleTime",
		"pressure": base + "/Process/ProcessPressure",

		# Production
		"totalParts": base + "/Production/TotalParts",
		"goodParts": base + "/Production/GoodParts",
		"rejectedParts": base + "/Production/RejectedParts",
		"productionRate": base + "/Production/ProductionRate",

		# Quality
		"defectRate": base + "/Quality/DefectRate",
		"firstPassYield": base + "/Quality/FirstPassYield",
		"temperatureOutOfRange": base + "/Quality/TemperatureOutOfRange",
		"cycleTimeOutOfRange": base + "/Quality/CycleTimeOutOfRange",
		"rejectReason": base + "/Quality/RejectReason",

		# Metrics
		"availability": base + "/Metrics/Availability",
		"performance": base + "/Metrics/Performance",
		"quality": base + "/Metrics/Quality",
		"oee": base + "/Metrics/OEE",

		# Inventory
		"rawMaterial": base + "/Inventory/RawMaterialInventory",
		"finishedGoods": base + "/Inventory/FinishedGoodsInventory",
		"rejectInventory": base + "/Inventory/RejectInventory",
		"finishedGoodsCapacity": base + "/Inventory/FinishedGoodsCapacity",
		"lowMaterialWarning": base + "/Inventory/LowMaterialWarning",
		"inventoryFullWarning": base + "/Inventory/InventoryFullWarning",

		# AGV
		"vehicleState": base + "/AGV/VehicleState",
		"vehicleLocation": base + "/AGV/VehicleLocation",
		"vehicleBattery": base + "/AGV/VehicleBattery",
		"vehicleLoadStatus": base + "/AGV/VehicleLoadStatus",
		"vehicleFault": base + "/AGV/VehicleFault",
		"charging": base + "/AGV/Charging",
		"missionStep": base + "/AGV/MissionStep",
		"missionCount": base + "/AGV/MissionCount",

		# Maintenance
		"cyclesSinceMaintenance": (
			base + "/Maintenance/CyclesSinceMaintenance"
		),
		"maintenanceThreshold": (
			base + "/Maintenance/MaintenanceThreshold"
		),
		"maintenanceDue": base + "/Maintenance/MaintenanceDue",
		"runtimeHours": base + "/Maintenance/RuntimeHours"
	}

	read_names = [
		"simulationEnabled",

		"running",
		"faulted",

		"temperature",
		"setpoint",
		"cycleTime",
		"targetCycleTime",

		"totalParts",
		"goodParts",
		"rejectedParts",

		"rawMaterial",
		"finishedGoods",
		"rejectInventory",
		"finishedGoodsCapacity",

		"vehicleState",
		"vehicleLocation",
		"vehicleBattery",
		"vehicleLoadStatus",
		"vehicleFault",
		"missionStep",
		"missionCount",

		"cyclesSinceMaintenance",
		"maintenanceThreshold",
		"runtimeHours"
	]

	read_paths = [paths[name] for name in read_names]
	qualified_values = system.tag.readBlocking(read_paths)

	values = {}

	for index, name in enumerate(read_names):
		values[name] = qualified_values[index].value

	# Read and convert current values
	simulation_enabled = bool(values["simulationEnabled"])

	running = bool(values["running"])
	faulted = bool(values["faulted"])

	temperature = float(values["temperature"])
	setpoint = float(values["setpoint"])
	cycle_time = float(values["cycleTime"])
	target_cycle_time = float(values["targetCycleTime"])

	total_parts = int(values["totalParts"])
	good_parts = int(values["goodParts"])
	rejected_parts = int(values["rejectedParts"])

	raw_material = int(values["rawMaterial"])
	finished_goods = int(values["finishedGoods"])
	reject_inventory = int(values["rejectInventory"])
	finished_goods_capacity = int(values["finishedGoodsCapacity"])

	vehicle_state = str(values["vehicleState"]).upper()
	vehicle_location = str(values["vehicleLocation"]).upper()
	vehicle_battery = float(values["vehicleBattery"])
	vehicle_load_status = str(values["vehicleLoadStatus"]).upper()
	vehicle_fault = bool(values["vehicleFault"])
	mission_step = int(values["missionStep"])
	mission_count = int(values["missionCount"])

	cycles_since_maintenance = int(
		values["cyclesSinceMaintenance"]
	)
	maintenance_threshold = int(
		values["maintenanceThreshold"]
	)
	runtime_hours = float(values["runtimeHours"])

	# Default calculated values
	motor_speed = 0
	production_rate = 0.0
	reject_reason = "NONE"

	temperature_out_of_range = False
	cycle_time_out_of_range = False

	conveyor_running = False
	inspection_running = False

	availability = 0.0
	performance = 0.0
	quality = 100.0
	oee = 0.0

	# Simulate process conditions
	if simulation_enabled:
		temperature += (setpoint - temperature) * 0.10
		temperature += random.uniform(-0.4, 0.4)

		pressure = 35.0 + random.uniform(-1.5, 1.5)
	else:
		pressure = 35.0


	temperature_out_of_range = (
		temperature < setpoint - 5.0
		or temperature > setpoint + 5.0
	)

	# Production simulation
	can_produce = (
		simulation_enabled
		and running
		and not faulted
		and raw_material > 0
		and not vehicle_fault
	)
	
	if can_produce:
		runtime_hours += 2.0 / 3600.0

	if can_produce:
		conveyor_running = True
		inspection_running = True

		cycle_time = (
			target_cycle_time
			+ random.uniform(-0.4, 0.7)
		)
		cycle_time = max(1.0, cycle_time)

		motor_speed = int(
			1200 + random.uniform(-35, 35)
		)

		production_rate = 3600.0 / cycle_time

		raw_material -= 1
		total_parts += 1
		cycles_since_maintenance += 1

		is_rejected = random.random() < 0.03

		if is_rejected:
			rejected_parts += 1
			reject_inventory += 1

			reject_reasons = [
				"TEMPERATURE",
				"DIMENSION",
				"SURFACE DEFECT",
				"INSPECTION FAILURE"
			]

			reject_reason = random.choice(reject_reasons)
		else:
			good_parts += 1
			finished_goods += 1

	else:
		motor_speed = 0
		production_rate = 0.0


	cycle_time_out_of_range = (
		cycle_time > target_cycle_time * 1.20
	)

	# Protect production totals
	expected_total = good_parts + rejected_parts

	if total_parts != expected_total:
		total_parts = expected_total

	# Production quality metrics
	if total_parts > 0:
		defect_rate = (
			float(rejected_parts)
			/ float(total_parts)
		) * 100.0

		first_pass_yield = (
			float(good_parts)
			/ float(total_parts)
		) * 100.0
	else:
		defect_rate = 0.0
		first_pass_yield = 100.0

	# OEE metrics
	if can_produce:
		availability = 100.0

		performance = min(
			100.0,
			(
				target_cycle_time
				/ cycle_time
			) * 100.0
		)
	else:
		availability = 0.0
		performance = 0.0

	quality = max(
		0.0,
		100.0 - defect_rate
	)

	oee = (
		(availability / 100.0)
		* (performance / 100.0)
		* (quality / 100.0)
		* 100.0
	)

	# Inventory warnings
	low_material_warning = raw_material <= 100

	inventory_full_warning = (
		finished_goods >= finished_goods_capacity
	)

	# Maintenance condition
	maintenance_due = (
		cycles_since_maintenance
		>= maintenance_threshold
	)

	# AGV mission state machine
	delivery_quantity = 20
	
	if vehicle_fault:
		vehicle_state = "FAULT"
		charging = False

	elif vehicle_battery < 20.0 and mission_step == 0:
		vehicle_state = "CHARGING"
		vehicle_location = "CHARGING STATION"
		vehicle_load_status = "EMPTY"
		charging = True
		
		vehicle_battery = min(
			100.0,
			vehicle_battery + 5.0
		)
		
		if vehicle_battery >= 90.0:
			vehicle_state = "IDLE"
			vehicle_location = "STAGING"
			vehicle_load_status = "EMPTY"
			charging = False

	else:
		charging = False
		
		if mission_step == 0:
			vehicle_state = "IDLE"
			vehicle_location = "STAGING"
			vehicle_load_status = "EMPTY"
			
			if finished_goods >= delivery_quantity:
				mission_step = 1
				
		elif mission_step == 1:
			vehicle_state = "DELIVERING"
			vehicle_location = "FINISHED GOODS"
			vehicle_load_status = "EMPTY"
			
			vehicle_battery = max(
				0.0,
				vehicle_battery - 1.0
			)
			
			mission_step = 2
			
		elif mission_step == 2:
			vehicle_state = "DELIVERING"
			vehicle_location = "FINISHED GOODS"
			vehicle_load_status = "LOADED"
			
			vehicle_battery = max(
				0.0,
				vehicle_battery - 1.0
			)
			
			mission_step = 3
			
		elif mission_step == 3:
			vehicle_state = "DELIVERING"
			vehicle_location = "WAREHOUSE"
			vehicle_load_status = "LOADED"
			
			quantity_delivered = min(
				delivery_quantity,
				finished_goods
			)
			
			finished_goods -= quantity_delivered
			
			vehicle_battery = max(
				0.0,
				vehicle_battery - 1.0
			)
			
			mission_step = 4
			
		elif mission_step == 4:
			vehicle_state = "RETURNING"
			vehicle_location = "EN ROUTE"
			vehicle_load_status = "EMPTY"
			
			vehicle_battery = max(
				0.0,
				vehicle_battery - 1.0
			)
			
			mission_step = 5
			
		elif mission_step == 5:
			vehicle_state = "IDLE"
			vehicle_location = "STAGING"
			vehicle_load_status = "EMPTY"
			
			mission_count += 1
			mission_step = 0
			
		else:
			vehicle_state = "IDLE"
			vehicle_location = "STAGING"
			vehicle_load_status = "EMPTY"
			mission_step = 0


	# System health
	system_healthy = (
		not faulted
		and not vehicle_fault
		and not temperature_out_of_range
		and not maintenance_due
	)

	# Write calculated values
	write_paths = [
		paths["temperature"],
		paths["motorSpeed"],
		paths["cycleTime"],
		paths["pressure"],

		paths["totalParts"],
		paths["goodParts"],
		paths["rejectedParts"],
		paths["productionRate"],

		paths["defectRate"],
		paths["firstPassYield"],
		paths["temperatureOutOfRange"],
		paths["cycleTimeOutOfRange"],
		paths["rejectReason"],

		paths["availability"],
		paths["performance"],
		paths["quality"],
		paths["oee"],

		paths["rawMaterial"],
		paths["finishedGoods"],
		paths["rejectInventory"],
		paths["lowMaterialWarning"],
		paths["inventoryFullWarning"],

		paths["conveyorRunning"],
		paths["inspectionRunning"],
		paths["systemHealthy"],

		paths["vehicleState"],
		paths["vehicleLocation"],
		paths["vehicleBattery"],
		paths["vehicleLoadStatus"],
		paths["charging"],
		paths["missionStep"],
		paths["missionCount"],

		paths["runtimeHours"],
		paths["cyclesSinceMaintenance"],
		paths["maintenanceDue"]
	]

	write_values = [
		round(temperature, 1),
		motor_speed,
		round(cycle_time, 1),
		round(pressure, 1),

		total_parts,
		good_parts,
		rejected_parts,
		round(production_rate, 1),

		round(defect_rate, 1),
		round(first_pass_yield, 1),
		temperature_out_of_range,
		cycle_time_out_of_range,
		reject_reason,

		round(availability, 1),
		round(performance, 1),
		round(quality, 1),
		round(oee, 1),

		raw_material,
		finished_goods,
		reject_inventory,
		low_material_warning,
		inventory_full_warning,

		conveyor_running,
		inspection_running,
		system_healthy,

		vehicle_state,
		vehicle_location,
		round(vehicle_battery, 1),
		vehicle_load_status,
		charging,
		mission_step,
		mission_count,

		round(runtime_hours, 3),
		cycles_since_maintenance,
		maintenance_due
	]

	results = system.tag.writeBlocking(
		write_paths,
		write_values
	)

	logger = system.util.getLogger(
		"ProductionCellSimulation"
	)

	logger.info(
		(
			"Running=%s Faulted=%s Healthy=%s "
			"Total=%s Good=%s Reject=%s "
			"Raw=%s Finished=%s OEE=%s"
		)
		% (
			running,
			faulted,
			system_healthy,
			total_parts,
			good_parts,
			rejected_parts,
			raw_material,
			finished_goods,
			round(oee, 1)
		)
	)