##changed the run dijktra function and added the functionality of pressing n for blocking the node
#also made changes in the c++ file for different agrc

import pygame
import subprocess
import os
import math
import random


# ============================================================
# SETTINGS
# ============================================================

WIDTH = 1200
HEIGHT = 800

FPS = 60

MARGIN = 50

NODE_RADIUS = 2

START_RADIUS = 8
END_RADIUS = 8  

ROAD_WIDTH = 1
PATH_WIDTH = 5



BASE_DIR = os.path.dirname(os.path.abspath(__file__))

GRAPH_FILE = os.path.join(BASE_DIR, "graph_data.txt")
NODES_FILE = os.path.join(BASE_DIR, "nodes_data.txt")
PATH_FILE = "path"

CPP_PROGRAM = os.path.join(BASE_DIR, "dijstra.exe")


# ============================================================
# LOAD NODE COORDINATES
# ============================================================

def load_node_coordinates(filename):

    nodes = {}

    with open(filename, "r") as file:

        for line in file:

            line = line.strip()

            if not line:
                continue

            parts = line.split()

            if len(parts) < 3:
                continue

            node_id = int(parts[0])

            latitude = float(parts[1])

            longitude = float(parts[2])

            nodes[node_id] = (
                latitude,
                longitude
            )

    print("Coordinates loaded:", len(nodes))

    return nodes


# ============================================================
# LOAD GRAPH
# ============================================================

def load_graph(filename):

    graph = []

    with open(filename, "r") as file:

        for line in file:

            line = line.strip()

            if not line:
                continue

            parts = line.split()

            if len(parts) < 3:
                continue

            u = int(parts[0])

            v = int(parts[1])

            weight = float(parts[2])

            graph.append((u, v, weight))

    print("Graph edges loaded:", len(graph))

    return graph


# ============================================================
# LOAD PATH.TXT
# ============================================================

def load_path(filename):

    start_node = None

    end_node = None
    
    distance = None


#### adding new blockable node

    block_node = None

    path = []

    if not os.path.exists(filename):

        return start_node, end_node, distance, path

    with open(filename, "r") as file:

        lines = file.readlines()

    reading_path = False

    for line in lines:

        line = line.strip()

        if not line:
            continue

        if line.startswith("NO_PATH"):

            return None, None, None, []

        if line.startswith("START "):

            start_node = int(line.split()[1])

        elif line.startswith("END "):

            end_node = int(line.split()[1])

        elif line.startswith("DISTANCE "):

            value = line.split()[1]

            value = value.replace("m", "")

            distance = float(value)

        elif line == "PATH":

            reading_path = True

        elif reading_path:

            path.append(int(line))

    return start_node, end_node, distance, path


# ============================================================
# CONVERT LAT/LON TO SCREEN COORDINATES
# ============================================================

def create_screen_coordinates(nodes):

    latitudes = [
        value[0]
        for value in nodes.values()
    ]

    longitudes = [
        value[1]
        for value in nodes.values()
    ]

    min_lat = min(latitudes)
    max_lat = max(latitudes)

    min_lon = min(longitudes)
    max_lon = max(longitudes)

    if max_lat == min_lat:
        max_lat += 0.000001

    if max_lon == min_lon:
        max_lon += 0.000001

    screen_nodes = {}

    for node_id, (lat, lon) in nodes.items():

        x = (
            (lon - min_lon)
            /
            (max_lon - min_lon)
        )

        y = (
            (max_lat - lat)
            /
            (max_lat - min_lat)
        )

        x = MARGIN + x * (
            WIDTH - 2 * MARGIN
        )

        y = MARGIN + y * (
            HEIGHT - 2 * MARGIN
        )

        screen_nodes[node_id] = (
            int(x),
            int(y)
        )

    return screen_nodes


# ============================================================
# FIND NEAREST NODE
# ============================================================

def find_nearest_node(
    mouse_position,
    screen_nodes
):

    mouse_x, mouse_y = mouse_position

    nearest_node = None

    minimum_distance = float("inf")

    for node_id, (x, y) in screen_nodes.items():

        distance = math.sqrt(
            (mouse_x - x) ** 2
            +
            (mouse_y - y) ** 2
        )

        if distance < minimum_distance:

            minimum_distance = distance

            nearest_node = node_id

    return nearest_node


# ============================================================
# RUN C++ DIJKSTRA
# ============================================================

# ============================================================
# RUN C++ DIJKSTRA
# ============================================================

def run_dijkstra(
    start_node,
    end_node,
    blocked_nodes,
    route_number
):

    print()
    print("========================================")
    print("Running Dijkstra")
    print("Route:", route_number)
    print("Start:", start_node)
    print("End:", end_node)
    print("Blocked:", blocked_nodes)
    print("========================================")

    # --------------------------------------------------------
    # Create filename for this route
    # --------------------------------------------------------

    path_filename = f"path{route_number}.txt"

    path_file = os.path.join(
        BASE_DIR,
        path_filename
    )

    # --------------------------------------------------------
    # Build C++ command
    # --------------------------------------------------------

    command = [
        CPP_PROGRAM,
        str(start_node),
        str(end_node),
        str(len(blocked_nodes))
    ]

    # --------------------------------------------------------
    # Add all blocked nodes
    # --------------------------------------------------------

    for blocked_node in blocked_nodes:

        command.append(
            str(blocked_node)
        )

    # --------------------------------------------------------
    # Add output filename
    # --------------------------------------------------------

    command.append(
        path_filename
    )

    print("Command:")
    print(command)

    try:

        result = subprocess.run(
            command,
            cwd=BASE_DIR,
            capture_output=True,
            text=True
        )

        print(result.stdout)

        if result.stderr:

            print("C++ ERROR:")
            print(result.stderr)

        # ----------------------------------------------------
        # Check whether C++ successfully created the file
        # ----------------------------------------------------

        if os.path.exists(path_file):

            print(
                "Path file created:",
                path_filename
            )

            return path_file

        else:

            print(
                "Path file was not created:",
                path_filename
            )

            return None

    except Exception as e:

        print("Could not run C++ program:")
        print(e)

        return None

# ============================================================
# DRAW GRAPH
# ============================================================

def draw_graph(
    screen,
    graph,
    screen_nodes
):

    for u, v, weight in graph:

        if u not in screen_nodes:
            continue

        if v not in screen_nodes:
            continue

        x1, y1 = screen_nodes[u]

        x2, y2 = screen_nodes[v]

        pygame.draw.line(
            screen,
            (100, 100, 100),
            (x1, y1),
            (x2, y2),
            ROAD_WIDTH
        )


# ============================================================
# DRAW PATH
# ============================================================

def draw_path(
    screen,
    path,
    screen_nodes
):

    if len(path) < 2:

        return

    points = []

    for node in path:

        if node in screen_nodes:

            points.append(
                screen_nodes[node]
            )

    if len(points) >= 2:

        pygame.draw.lines(
            screen,
            (255, 50, 50),
            False,
            points,
            PATH_WIDTH
        )


def draw_all_paths(
    screen,
    routes,
    screen_nodes
):

    for route in routes:

        path = route["path"]

        draw_path(
            screen,
            path,
            screen_nodes
        )


# ============================================================
# GENERATE RANDOM START, END AND BLOCKED NODES
# ============================================================

def generate_random_points(
    screen_nodes,
    number_of_starts,
    number_of_ends,
    number_of_blocked
):

    all_nodes = list(
        screen_nodes.keys()
    )

    total_required = (
        number_of_starts
        + number_of_ends
        + number_of_blocked
    )

    if total_required > len(all_nodes):

        print(
            "Error: Not enough nodes available."
        )

        return [], [], []

    # Shuffle all nodes randomly

    random.shuffle(all_nodes)

    # --------------------------------------------------------
    # Select START nodes
    # --------------------------------------------------------

    start_nodes = all_nodes[
        0:number_of_starts
    ]

    # --------------------------------------------------------
    # Select END nodes
    # --------------------------------------------------------

    end_nodes = all_nodes[
        number_of_starts:
        number_of_starts + number_of_ends
    ]

    # --------------------------------------------------------
    # Select BLOCKED nodes
    # --------------------------------------------------------

    blocked_start = (
        number_of_starts
        + number_of_ends
    )

    blocked_nodes = all_nodes[
        blocked_start:
        blocked_start + number_of_blocked
    ]

    return (
        start_nodes,
        end_nodes,
        blocked_nodes
    )



# ============================================================
# DRAW SELECTED START NODE
# ============================================================

def draw_start(
    screen,
    start_nodes,
    screen_nodes
):

    for node in start_nodes:

        if node not in screen_nodes:
            continue

        x, y = screen_nodes[node]

        pygame.draw.circle(
            screen,
            (0, 255, 0),
            (x, y),
            START_RADIUS
        )


# ============================================================
# DRAW SELECTED END NODE
# ============================================================

def draw_end(
    screen,
    end_nodes,
    screen_nodes
):

    for node in end_nodes:

        if node not in screen_nodes:
            continue

        x, y = screen_nodes[node]

        pygame.draw.circle(
            screen,
            (255, 0, 0),
            (x, y),
            END_RADIUS
        )

# ============================================================
# DRAW BLOCKED NODE
# ============================================================

def draw_blocked(
    screen,
    blocked_nodes,
    screen_nodes
):

    for node in blocked_nodes:

        if node not in screen_nodes:
            continue

        x, y = screen_nodes[node]

        pygame.draw.circle(
            screen,
            (0,0,255),
            (x, y),
            START_RADIUS
        )


# ============================================================
# DRAW INFORMATION
# ============================================================

def draw_information(
    screen,
    font,
    start_nodes,
    end_nodes,
    blocked_nodes,
    routes
):

    title = font.render(
        "Jodhpur Multi-Route Dijkstra",
        True,
        (255, 255, 255)
    )

    screen.blit(
        title,
        (20, 15)
    )

    text = font.render(
        f"Start nodes: {len(start_nodes)}",
        True,
        (0, 255, 0)
    )

    screen.blit(
        text,
        (20, 50)
    )

    text = font.render(
        f"End nodes: {len(end_nodes)}",
        True,
        (255, 100, 100)
    )

    screen.blit(
        text,
        (20, 80)
    )

    text = font.render(
        f"Blocked nodes: {len(blocked_nodes)}",
        True,
        (255, 165, 0)
    )

    screen.blit(
        text,
        (20, 110)
    )

    text = font.render(
        f"Routes: {len(routes)}",
        True,
        (255, 255, 255)
    )

    screen.blit(
        text,
        (20, 140)
    )

    y = 170

    for i, route in enumerate(routes, start=1):

        if route["distance"] is not None:

            text = font.render(
                f"Route {i}: {route['distance']:.2f} m",
                True,
                (255, 255, 255)
            )

        else:

            text = font.render(
                f"Route {i}: NO PATH",
                True,
                (255, 255, 255)
            )

        screen.blit(
            text,
            (20, y)
        )

        y += 25

    text = font.render(
        "Press R to generate a new random scenario",
        True,
        (200, 200, 200)
    )

    screen.blit(
        text,
        (20, y + 10)
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("Loading data...")


    nodes = load_node_coordinates(
        NODES_FILE
    )


    graph = load_graph(
        GRAPH_FILE
    )


    if not nodes:

        print("No coordinates found.")

        return


    if not graph:

        print("No graph found.")

        return


    screen_nodes = create_screen_coordinates(
        nodes
    )


    NUMBER_OF_STARTS = 5
    NUMBER_OF_ENDS = 5
    NUMBER_OF_BLOCKED = 10



    # ============================================================
    # GENERATE RANDOM NODES
    # ============================================================

    start_nodes, end_nodes, blocked_nodes = generate_random_points(
        screen_nodes,
        NUMBER_OF_STARTS,
        NUMBER_OF_ENDS,
        NUMBER_OF_BLOCKED
    )

    print()
    print("========================================")
    print("RANDOM NODES GENERATED")
    print("========================================")

    print("Start nodes:")
    for node in start_nodes:
        print(node)

    print()

    print("End nodes:")
    for node in end_nodes:
        print(node)

    print()

    print("Blocked nodes:")
    for node in blocked_nodes:
        print(node)

    print("========================================")




    # ============================================================
    # RUN ALL ROUTES
    # ============================================================

    routes = []

    for i, (start_node, end_node) in enumerate(
        zip(start_nodes, end_nodes),
        start=1
    ):

        path_file = run_dijkstra(
            start_node,
            end_node,
            blocked_nodes,
            i
        )

        if path_file is not None:

            (
                route_start,
                route_end,
                distance,
                path
            ) = load_path(path_file)

            routes.append({
                "start": route_start,
                "end": route_end,
                "distance": distance,
                "path": path
            })

    print()
    print("========================================")
    print("ALL ROUTES GENERATED")
    print("Number of routes:", len(routes))
    print("========================================")

        # --------------------------------------------------------
        # INITIALIZE PYGAME
        # --------------------------------------------------------

    pygame.init()


    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )


    pygame.display.set_caption(
        "Jodhpur Dijkstra Route Finder"
    )


    clock = pygame.time.Clock()


    font = pygame.font.SysFont(
        "Arial",
        20
    )


    # --------------------------------------------------------
    # VARIABLES
    # --------------------------------------------------------

    


    running = True


    # ========================================================
    # MAIN LOOP
    # ========================================================
    
    while running:


        # ----------------------------------------------------
        # EVENTS
        # ----------------------------------------------------

        
        for event in pygame.event.get():


            if event.type == pygame.QUIT:

                running = False


            # -----------------------------------------------
            # R = RESET
            # -----------------------------------------------

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_r:

                    print()
                    print("========================================")
                    print("Generating new random scenario...")
                    print("========================================")

                    # ------------------------------------------------
                    # Delete old path files
                    # ------------------------------------------------

                    for i in range(1, NUMBER_OF_STARTS + 1):

                        old_file = os.path.join(
                            BASE_DIR,
                            f"path{i}.txt"
                        )

                        if os.path.exists(old_file):
                            os.remove(old_file)

                    # ------------------------------------------------
                    # Generate new random nodes
                    # ------------------------------------------------

                    start_nodes, end_nodes, blocked_nodes = generate_random_points(
                        screen_nodes,
                        NUMBER_OF_STARTS,
                        NUMBER_OF_ENDS,
                        NUMBER_OF_BLOCKED
                    )

                    print("New start nodes:", start_nodes)
                    print("New end nodes:", end_nodes)
                    print("New blocked nodes:", blocked_nodes)

                    # ------------------------------------------------
                    # Generate new routes
                    # ------------------------------------------------

                    routes = []

                    for i, (start_node, end_node) in enumerate(
                        zip(start_nodes, end_nodes),
                        start=1
                    ):

                        path_file = run_dijkstra(
                            start_node,
                            end_node,
                            blocked_nodes,
                            i
                        )

                        if path_file is not None:

                            route_start, route_end, distance, path = load_path(
                                path_file
                            )

                            routes.append({
                                "start": route_start,
                                "end": route_end,
                                "distance": distance,
                                "path": path
                            })

                    print()
                    print("New routes generated:", len(routes))


        # ----------------------------------------------------
        # DRAW
        # ----------------------------------------------------

        screen.fill(
            (25, 25, 25)
        )


        # Complete graph
        draw_graph(
            screen,
            graph,
            screen_nodes
        )


        # Shortest path
        draw_all_paths(
            screen,
            routes,
            screen_nodes
        )


        # Start
        draw_start(
            screen,
            start_nodes,
            screen_nodes
        )


        # End
        draw_end(
            screen,
            end_nodes,
            screen_nodes
        )


        #blocked_node

        draw_blocked(
            screen,
            blocked_nodes,
            screen_nodes
        )




        # Information
        draw_information(
            screen,
            font,
            start_nodes,
            end_nodes,
            blocked_nodes,
            routes
        )


        pygame.display.flip()


        clock.tick(FPS)


    pygame.quit()


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    main()