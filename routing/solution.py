'''
Solution for routing problem.

All calculations that can be done with input and output should be done in other module.
e.g.: cost per route.

Struct: {
    status: "ROUTING_SUCCESS"
    data: {
        objective_value: int
        paths : [[string]]
    }
}
'''

import matplotlib.pyplot as plt
import itertools

status = {
    0: "ROUTING_NOT_SOLVED",
    1: "ROUTING_SUCCESS",
    2: "ROUTING_PARTIAL_SUCCESS_LOCAL_OPTIMUM_NOT_REACHED",
    3: "ROUTING_FAIL",
    4: "ROUTING_FAIL_TIMEOUT",
    5: "ROUTING_INVALID",
    6: "ROUTING_INFEASIBLE",
    7: "ROUTING_OPTIMAL",
    8: "PICKUP_AND_DELIVERY_NO_ORDER",
    9: "PICKUP_AND_DELIVERY_LIFO",
    10: "PICKUP_AND_DELIVERY_FIFO",
}

def format_solution(manager, routing, solution):
    output = {
        "status": status[routing.status()],
        "data": None
    }

    if solution is not None:
        output["data"] = {
            "objective_value": solution.ObjectiveValue(),
            "paths": paths(manager, routing, solution)
        }
    return output

def paths(manager, routing, solution):
    path_list = []
    for vehicle_id in range(routing.vehicles()):
        path = []

        index = routing.Start(vehicle_id)
        node = manager.IndexToNode(index)
        path.append(str(node))

        while not routing.IsEnd(index):
            next_index = solution.Value(routing.NextVar(index))
            next_node = manager.IndexToNode(next_index)

            path.append(str(next_node))

            index = next_index

        path_list.append(path)
    return path_list

def plot_solution(model, solution):
    plt.figure(figsize=(14, 10), dpi=300)

    # Plot city indices
    locations = [(location["coords"]["lng"], location["coords"]["lat"]) for location in model["locations"]]
    plt.scatter([xy[0] for xy in locations], [xy[1] for xy in locations], marker='.', color='black')
    for index, (x, y) in enumerate(locations):
        plt.text(x, y, str(index), color="black", fontsize=9, ha='right', va='bottom')

    if solution is not None:
        # If you have many routes, itertools.cycle helps in cycling through colors
        color_cycle = itertools.cycle(plt.rcParams['axes.prop_cycle'].by_key()['color'])

        for route in solution["paths"]:
            # Extract city coordinates in the order they are visited for this route
            x = [locations[int(city_index)][0] for city_index in route]
            y = [locations[int(city_index)][1] for city_index in route]

            # Add the start city to the end of the route to close the loop
            x.append(x[0])
            y.append(y[0])

            # Plot the route with a unique color
            plt.plot(x, y, 'o-', markersize=8, linewidth=1, color=next(color_cycle))

    plt.xlabel('Longitude')
    plt.ylabel('Latitude')
    plt.title('Vehicle Routing')
    plt.show()