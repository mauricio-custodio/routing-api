import json
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

from .solution import format_solution, plot_solution

first_solution_strategy = {
    "PATH_CHEAPEST_ARC": routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC,
    "UNSET": routing_enums_pb2.FirstSolutionStrategy.UNSET,
    "AUTOMATIC": routing_enums_pb2.FirstSolutionStrategy.AUTOMATIC,
    "PATH_CHEAPEST_ARC": routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC,
    "PATH_MOST_CONSTRAINED_ARC": routing_enums_pb2.FirstSolutionStrategy.PATH_MOST_CONSTRAINED_ARC,
    "EVALUATOR_STRATEGY": routing_enums_pb2.FirstSolutionStrategy.EVALUATOR_STRATEGY,
    "SAVINGS": routing_enums_pb2.FirstSolutionStrategy.SAVINGS,
    "SWEEP": routing_enums_pb2.FirstSolutionStrategy.SWEEP,
    "CHRISTOFIDES": routing_enums_pb2.FirstSolutionStrategy.CHRISTOFIDES,
    "ALL_UNPERFORMED": routing_enums_pb2.FirstSolutionStrategy.ALL_UNPERFORMED,
    "BEST_INSERTION": routing_enums_pb2.FirstSolutionStrategy.BEST_INSERTION,
    "PARALLEL_CHEAPEST_INSERTION": routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION,
    "SEQUENTIAL_CHEAPEST_INSERTION": routing_enums_pb2.FirstSolutionStrategy.SEQUENTIAL_CHEAPEST_INSERTION,
    "LOCAL_CHEAPEST_INSERTION": routing_enums_pb2.FirstSolutionStrategy.LOCAL_CHEAPEST_INSERTION,
    "LOCAL_CHEAPEST_COST_INSERTION": routing_enums_pb2.FirstSolutionStrategy.LOCAL_CHEAPEST_COST_INSERTION,
    "GLOBAL_CHEAPEST_ARC": routing_enums_pb2.FirstSolutionStrategy.GLOBAL_CHEAPEST_ARC,
    "LOCAL_CHEAPEST_ARC": routing_enums_pb2.FirstSolutionStrategy.LOCAL_CHEAPEST_ARC,
    "FIRST_UNBOUND_MIN_VALUE": routing_enums_pb2.FirstSolutionStrategy.FIRST_UNBOUND_MIN_VALUE,
}

local_search_metaheuristic = {
    "UNSET": routing_enums_pb2.LocalSearchMetaheuristic.UNSET,
    "AUTOMATIC": routing_enums_pb2.LocalSearchMetaheuristic.AUTOMATIC,
    "GREEDY_DESCENT": routing_enums_pb2.LocalSearchMetaheuristic.GREEDY_DESCENT,
    "GUIDED_LOCAL_SEARCH": routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH,
    "SIMULATED_ANNEALING": routing_enums_pb2.LocalSearchMetaheuristic.SIMULATED_ANNEALING,
    "TABU_SEARCH": routing_enums_pb2.LocalSearchMetaheuristic.TABU_SEARCH,
    "GENERIC_TABU_SEARCH": routing_enums_pb2.LocalSearchMetaheuristic.GENERIC_TABU_SEARCH,
}

def solve_routing(data, data_type="object", fn_test_feature=None, fn_dbg_solution=None):
    # Converts data to object when type is JSON
    data = decode_json(data, data_type)

    # Build indexes and routing model
    manager, routing = set_routing_model(data)

    # Dimensions
    transit_indexes = set_all_dimensions(data, manager, routing)

    # Dropping visits
    set_opportunity_cost(data, manager, routing)

    set_vehicle_assignments(data, manager, routing)

    # Pickups and Deliveries
    set_pickups_and_deliveries(data, manager, routing)

    # Search params
    search_parameters = set_search_parameters(data)

    # Experimental feature
    if fn_test_feature is not None:
        fn_test_feature(data, manager, routing)

    # Solution
    solution = routing.SolveWithParameters(search_parameters)

    # Debug solution
    if fn_dbg_solution is not None:
        fn_dbg_solution(data, manager, routing, solution)


    return format_solution(manager, routing, solution)

def decode_json(data, data_type):
    if type(data_type) == bytes:
        data_type = data_type.decode("utf-8")

    # Converts data type
    if data_type == "json":
        # Guard functions
        if type(data) != bytes:
            raise "Argument must be a JSON string"
        
        # Convert json into python object
        json_string = data.decode("utf-8")
        data = json.loads(json_string)
    return data

def set_routing_model(data):
    node_count = len(data["dimensions"][0]["values"])
    vehicle_count = len(data["vehicles"]) 
    vehicle_origins = list(map(int, [vehicle.get("start_at") or 0 for vehicle in data["vehicles"]]))
    vehicle_destinations = list(map(int, [vehicle.get("end_at") or vehicle_origins[index] for (index, vehicle) in enumerate(data["vehicles"])]))

    manager = pywrapcp.RoutingIndexManager(node_count, vehicle_count, vehicle_origins, vehicle_destinations)
    routing = pywrapcp.RoutingModel(manager)

    return manager, routing

def set_all_dimensions(data, manager, routing):
    indexes = []
    all_dimensions = data["dimensions"]
    for data_dimension in all_dimensions:
        vehicles_capacities = capacity_array(data_dimension, data["vehicles"])
        transit_index = set_dimension(data_dimension, vehicles_capacities, manager, routing)
        indexes.append(transit_index)
        if is_arc_cost(data_dimension, all_dimensions):
            routing.SetArcCostEvaluatorOfAllVehicles(transit_index)
    return indexes

def is_arc_cost(data_dimension, all_dimensions):
    return len(all_dimensions) == 1 or data_dimension.get("is_objective") is True

def get_arc_cost_dimension(all_dimensions):
    for data_dimension in all_dimensions:
        if is_arc_cost(data_dimension, all_dimensions):
            return data_dimension

def capacity_array(dimension, vehicles):
    default_capacity = dimension.get("capacity")
    capacities = [vehicle.get("capacities") for vehicle in vehicles]
    capacities = [
        capacity.get(dimension["name"]) 
        if capacity is not None 
        else default_capacity 
        for capacity in capacities
    ]

    if all(capacity is None for capacity in capacities):
        capacities = None
    else:
        # Replace None values for Inf
        inf = int(1e9)   # Be careful, this maybe cause issues one day
        capacities = [inf if capacity is None else capacity for capacity in capacities]

    return capacities

def set_dimension(data_dimension, vehicles_capacities, manager, routing):
    transit_index = set_transit_index(data_dimension, manager, routing)
    set_dimension_capacity(data_dimension, transit_index, vehicles_capacities, routing)
    return transit_index

def set_transit_index(data_dimension, manager, routing):
    transit_index = None
    if type(data_dimension["values"][0]) is list:
        # BUG - Somehow using RegisterTransitMatrix is not the same as this callback logic
        # transit_index = routing.RegisterTransitMatrix(data_dimension["values"])
        def transit_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return data_dimension["values"][from_node][to_node]

        transit_index = routing.RegisterTransitCallback(transit_callback)

    elif type(data_dimension["values"][0]) is int:
        # RegisterUnaryTransitVector is exactly the same as the callback below
        # transit_index = routing.RegisterUnaryTransitVector(data_dimension["values"])
        # comment#1
        def transit_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            return data_dimension["values"][from_node]
        transit_index = routing.RegisterTransitCallback(transit_callback)
    return transit_index

def set_dimension_capacity(data_dimension, transit_index, vehicles_capacities, routing):
    # TIL
    # AddDimension()
    #     Useful for scenarios where the dimension's value depends only on the nodes and not on which vehicle is used.
    # AddDimensionWithVehicleTransits()
    #     Useful when transit costs vary by vehicle, such as vehicles having different speeds or fuel efficiencies.
    # AddDimensionWithVehicleCapacity()
    #     Useful when vehicles have different maximum capacities, like varying sizes of delivery trucks.
    # AddDimensionWithVehicleTransitAndCapacity()
    #     Best suited for scenarios where both the transit costs and the capacities vary by vehicle, offering the most flexibility in defining vehicle-specific constraints.
    dimension_name = data_dimension["name"]

    if vehicles_capacities is not None:
        routing.AddDimensionWithVehicleCapacity(
            transit_index,
            data_dimension.get("slack_max") or 0,
            vehicles_capacities,
            data_dimension.get("fix_start_cumul_to_zero") or True,
            dimension_name,
        )

        if data_dimension.get("global_span_cost_coefficient") is not None:
            dimension = routing.GetDimensionOrDie(dimension_name)
            value = data_dimension.get("global_span_cost_coefficient")
            dimension.SetGlobalSpanCostCoefficient(value)

def set_opportunity_cost(data, manager, routing):
    opportunity_cost = data.get("opportunity_cost")
    all_nodes = range(0, manager.GetNumberOfNodes())

    if opportunity_cost is not None:
        if type(opportunity_cost) is int:
            "constant"
            for node in all_nodes:
                routing.AddDisjunction([manager.NodeToIndex(node)], opportunity_cost)

        elif type(opportunity_cost) is list:
            if type(opportunity_cost[0]) is int:
                "vector"
                for node in all_nodes:
                    routing.AddDisjunction([manager.NodeToIndex(node)], opportunity_cost[node])

            elif type(opportunity_cost[0]) is list:
                raise "opportunity_cost is not expecting to be a matrix"

def set_vehicle_assignments(data, manager, routing):
    for vehicle_id, vehicle in enumerate(data["vehicles"]):
        forbidden = vehicle.get("forbidden_assignments")
        if forbidden is not None:
            for location in forbidden:
                index = manager.NodeToIndex(int(location))
                routing.VehicleVar(index).RemoveValue(vehicle_id)

def set_pickups_and_deliveries(data, manager, routing):
    if data.get("pickups_deliveries") is not None:
        cost_dimension_data = get_arc_cost_dimension(data["dimensions"])
        cost_dimension_name = cost_dimension_data["name"]
        cost_dimension = routing.GetDimensionOrDie(cost_dimension_name)

        for request in data["pickups_deliveries"]:
            pickup_index = manager.NodeToIndex(int(request[0]))
            delivery_index = manager.NodeToIndex(int(request[1]))
            # (1) Notifies that index1 and index2 form a pair of nodes which should belong
            # to the same route.
            routing.AddPickupAndDelivery(pickup_index, delivery_index)
            # (2) The following line adds the requirement that each item must be picked up 
            # and delivered by the same vehicle.
            routing.solver().Add(
                routing.VehicleVar(pickup_index) == routing.VehicleVar(delivery_index)
            )
            # (3) Finally, we add the obvious requirement that each item must be picked up 
            # before it is delivered. To do so, we require that a vehicle's cumulative 
            # distance at an item's pickup location is at most its cumulative distance 
            # at the delivery location.
            routing.solver().Add(
                cost_dimension.CumulVar(pickup_index)
                <= cost_dimension.CumulVar(delivery_index)
            )
            # TIL (1) and (2) are not the same, even though they describe the same functionality.
            # 1 + 2  = Works
            # Only 1 = Works
            # Only 2 = Breaks, does not find a solution
            # ¯\_(ツ)_/¯

def set_search_parameters(data):
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()

    if data.get("search_parameters") is not None:
        config = data.get("search_parameters")

        search_parameters = set_first_solution_strategy(search_parameters, config)
        search_parameters = set_local_search_metaheuristic(search_parameters, config)
        search_parameters = set_time_limit(search_parameters, config)
        search_parameters = set_log_search(search_parameters, config)
    
    return search_parameters

def set_first_solution_strategy(search_parameters, config):
    if config.get("first_solution_strategy") is not None:
        value = first_solution_strategy.get(config["first_solution_strategy"])
        if value is None:
            raise "first_solution_strategy '{value}' not implemented"
        search_parameters.first_solution_strategy = value
    return search_parameters

def set_local_search_metaheuristic(search_parameters, config):
    if config.get("local_search_metaheuristic") is not None:
        value = local_search_metaheuristic.get(config["local_search_metaheuristic"])
        if value is None:
            raise "local_search_metaheuristic '{value}' not implemented"
        search_parameters.local_search_metaheuristic = value
    return search_parameters

def set_time_limit(search_parameters, config):
    if config.get("time_limit") is not None:
            if config["time_limit"].get("seconds") is not None:
                search_parameters.time_limit.seconds = config["time_limit"].get("seconds")
            else:
                raise "TODO: search_parameters.time_limit"
    return search_parameters

def set_log_search(search_parameters, config):
    if config.get("log_search") is not None:
        search_parameters.log_search = config.get("log_search")
    return search_parameters