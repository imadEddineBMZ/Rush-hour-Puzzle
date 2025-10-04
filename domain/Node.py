import time
from collections import deque
import heapq
from copy import deepcopy

class Node:
    def __init__(self, state, parent=None, action=None, g=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.g = g
        self.f = 0
    
    def __lt__(self, other):
        return self.f < other.f
    
    def getPath(self):
        path = []
        current = self
        while current:
            path.append(current.state)
            current = current.parent
        return path[::-1]
    
    def getSolution(self):
        solution = []
        current = self
        while current.parent:
            solution.append(current.action)
            current = current.parent
        return solution[::-1]
    
    def setF(self, heuristic_func):
        h = heuristic_func(self.state)
        self.f = self.g + h

def heuristic_h1(state):
    for vehicle in state.vehicles:
        if vehicle['id'] == 'X':
            if vehicle['orientation'] == 'H':
                distance = (state.board_width - 1) - (vehicle['x'] + vehicle['length'] - 1)
                return max(0, distance)
    return float('inf')

def heuristic_h2(state):
    h1_value = heuristic_h1(state)
    red_car = None
    for vehicle in state.vehicles:
        if vehicle['id'] == 'X':
            red_car = vehicle
            break
    
    if not red_car or red_car['orientation'] != 'H':
        return float('inf')
    blocking_count = 0
    red_car_y = red_car['y']
    red_car_right = red_car['x'] + red_car['length']
    
    for x in range(red_car_right, state.board_width):
        if state.board[red_car_y][x] != ' ':
            blocking_count += 1
    
    return h1_value + blocking_count

def heuristic_h3(state):
    """
    Custom heuristic: h2 + Total_Blockers_to_Move
    """
    h2_value = heuristic_h2(state)
    red_car = None
    for vehicle in state.vehicles:
        if vehicle['id'] == 'X':
            red_car = vehicle
            break

    if not red_car or red_car['orientation'] != 'H':
        return float('inf')

    penalty = 0
    red_car_y = red_car['y']
    red_car_right_x = red_car['x'] + red_car['length']
    processed_vertical_blockers = set()
    for x in range(red_car_right_x, state.board_width):
        cell_id = state.board[red_car_y][x]
        if cell_id != ' ' and cell_id != '#' and cell_id != 'X' and cell_id not in processed_vertical_blockers:
            blocking_vehicle = None
            for vehicle in state.vehicles:
                if vehicle['id'] == cell_id:
                    blocking_vehicle = vehicle
                    break

            if blocking_vehicle and blocking_vehicle['orientation'] == 'V': 

                processed_vertical_blockers.add(cell_id) 

                
                blocker_x = blocking_vehicle['x']
                
                
                count_above = 0
                unique_blockers_above = set()
                
                for y in range(blocking_vehicle['y'] - 1, -1, -1):
                    above_cell_id = state.board[y][blocker_x]
                    
                    if above_cell_id == '#':
                        count_above = float('inf') 
                        break
                    elif above_cell_id != ' ' and above_cell_id != cell_id and above_cell_id not in unique_blockers_above:
                        
                        unique_blockers_above.add(above_cell_id)
                        count_above += 1
                
                if count_above == float('inf'):
                     count_above = float('inf')


               
                count_below = 0
                unique_blockers_below = set()
                
                blocker_bottom_y = blocking_vehicle['y'] + blocking_vehicle['length']
                for y in range(blocker_bottom_y, state.board_height):
                    below_cell_id = state.board[y][blocker_x]
                    
                    if below_cell_id == '#':
                        count_below = float('inf')
                        break
                    elif below_cell_id != ' ' and below_cell_id != cell_id and below_cell_id not in unique_blockers_below:
                        
                        unique_blockers_below.add(below_cell_id)
                        count_below += 1
                        
                if count_below == float('inf'): 
                    count_below = float('inf')
                    
                min_moves_to_free = min(count_above, count_below)
                
                if min_moves_to_free != float('inf'):
                    penalty += min_moves_to_free

    return h2_value + penalty

def bfs(initial_state):
    if initial_state.isGoal():
        return Node(initial_state), 1, 0
    frontier = deque([Node(initial_state)])
    visited = {initial_state}
    nodes_explored = 0
    max_frontier_size = 1
    
    while frontier:
        max_frontier_size = max(max_frontier_size, len(frontier))
        node = frontier.popleft()
        nodes_explored += 1
        
        for action, successor_state in node.state.successorFunction():
            if successor_state not in visited:
                visited.add(successor_state)
                child_node = Node(successor_state, node, action, node.g + 1)
                
                if successor_state.isGoal():
                    return child_node, nodes_explored, max_frontier_size
                
                frontier.append(child_node)
    
    return None, nodes_explored, max_frontier_size

def a_star(initial_state, heuristic_func):
    if initial_state.isGoal():
        return Node(initial_state), 1, 0
    
    frontier = []
    initial_node = Node(initial_state)
    initial_node.setF(heuristic_func)
    heapq.heappush(frontier, initial_node)
    
    visited = {}
    nodes_explored = 0
    max_frontier_size = 1
    
    while frontier:
        max_frontier_size = max(max_frontier_size, len(frontier))
        node = heapq.heappop(frontier)
        
        if node.state in visited and visited[node.state] <= node.g:
            continue
            
        visited[node.state] = node.g
        nodes_explored += 1
        
        if node.state.isGoal():
            return node, nodes_explored, max_frontier_size
        
        for action, successor_state in node.state.successorFunction():
            child_node = Node(successor_state, node, action, node.g + 1)
            child_node.setF(heuristic_func)
            
            if successor_state not in visited or visited[successor_state] > child_node.g:
                heapq.heappush(frontier, child_node)
    
    return None, nodes_explored, max_frontier_size
def __lt__(self, other):
        """For priority queue comparison"""
        return self.f < other.f
    
def __eq__(self, other):
    """Check if two nodes have the same state"""
    if not isinstance(other, Node):
        return False
    return self.state.board == other.state.board