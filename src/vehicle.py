import random as rng
import math
from dataclasses import dataclass
from graph import Graph

@dataclass
class Vehicle:
    id: int
    edge: tuple[int, int]
    progress: float = 0.0       # [0, 1]
    #max_speed: float            # clamp using weights (representing speed limit)

    # for now take step and go to random next node: everybody likes random, right?
    def step(self, graph):
        u, v = self.edge

        if self.progress >= 1.0:
                    self.progress = 1.0
                    neighbors = [n for n in graph.neighbors(v) if n!= u] 
                    if neighbors:
                        next_node = rng.choice(neighbors)
                        self.edge = (v, next_node)
                        self.progress = 0.0
                    return
        
        weight = graph.edge_weight(u, v)
        # use a speed limit as weight FACTOR rather than DENOMINATOR
        real_speed = min(self.max_speed, 1 / weight)
        self.progress += real_speed

    def cords(self, graph, lane_scale):
        u, v = self.edge
        x1, y1 = graph.node_pos(u)
        x2, y2 = graph.node_pos(v)
        t = min(max(self.progress, 0), 1.0)

        # time step
        cx, cy = x1 + t * (x2-x1), y1 + t * (y2-y1)

        # experimental: right-side driving
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length > 0:
            offset = graph.edge_width(u, v) * lane_scale
            #n_x = dy/L, n_y = -dx/L
            cx += (dy / length) * offset
            cy += (-dx / length) * offset

        return cx, cy

@dataclass
class Car(Vehicle):
    max_speed: float = 1.5        # car go vroom

def random_start_edge(graph):
    nodes = [node for node in graph.graph.nodes() if graph.neighbors(node)]
    u = rng.choice(nodes)
    v = rng.choice(graph.neighbors(u))
    
    return (u, v)

class Fleet:
    """
    Intializer we use to create many vehicles: abstract away loops in other functions.
    """
    def __init__(self, graph, vehicle_types):
        self.graph = graph
        self.vehicles = []
        active_nodes = [node for node in graph.graph.nodes() if graph.neighbors(node)]

        for vehicle_id, vehicle_cls in enumerate(vehicle_types):
            u = rng.choice(active_nodes)
            v = rng.choice(graph.neighbors(u))
            self.vehicles.append(vehicle_cls(id=vehicle_id, edge=(u, v)))

    def step_all(self):
        for vehicle in self.vehicles:
            vehicle.step(self.graph)

    def positions(self):
        return [vehicle.cords(self.graph) for vehicle in self.vehicles]
