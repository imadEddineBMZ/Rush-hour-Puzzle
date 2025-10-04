import time
from collections import deque
import heapq
from copy import deepcopy

class RushHourPuzzle:
    def __init__(self, csv_file=None):
        self.board_height = 6
        self.board_width = 6
        self.vehicles = []
        self.walls = []
        self.board = []
        
        if csv_file:
            self.setVehicles(csv_file)
        self.setBoard()
        
        
    def setVehicles(self, csv_file):
        with open(csv_file, 'r') as file:
            lines = file.readlines()
    
        first_line = lines[0].strip().split(',')
        self.board_width = int(first_line[0])
        self.board_height = int(first_line[1])
    
        for line in lines[1:]:
            # Skip empty lines
            line = line.strip()
            if not line:
             continue
            
            parts = line.split(',')
        
            if len(parts) < 5:
                continue
        
            vehicle_id = parts[0]
            x = int(parts[1])
            y = int(parts[2])
            orientation = parts[3]
            length = int(parts[4])
            
            if vehicle_id == '#':
                self.walls.append((x, y))
            else:
                self.vehicles.append({
                    'id': vehicle_id,
                    'x': x,
                    'y': y,
                    'orientation': orientation,
                    'length': length
            })
    
    def setBoard(self):
        self.board = [[' ' for _ in range(self.board_width)] for _ in range(self.board_height)]
        for wall_x, wall_y in self.walls:
            if 0 <= wall_x < self.board_width and 0 <= wall_y < self.board_height:
                self.board[wall_y][wall_x] = '#'
        for vehicle in self.vehicles:
            x, y = vehicle['x'], vehicle['y']
            orientation = vehicle['orientation']
            length = vehicle['length']
            vehicle_id = vehicle['id']
            
            if orientation == 'H':
                for i in range(length):
                    if 0 <= x + i < self.board_width and 0 <= y < self.board_height:
                        self.board[y][x + i] = vehicle_id
            else:  
                for i in range(length):
                    if 0 <= x < self.board_width and 0 <= y + i < self.board_height:
                        self.board[y + i][x] = vehicle_id
    
    def isGoal(self):
        for vehicle in self.vehicles:
            if vehicle['id'] == 'X':
                if vehicle['orientation'] == 'H':
                    return vehicle['x'] + vehicle['length'] - 1 == self.board_width - 1
                else:
                    return False
        return False
    
    def isValidPosition(self, x, y, vehicle_id):
        """Check if position is valid and not occupied by other vehicles"""
        if x < 0 or x >= self.board_width or y < 0 or y >= self.board_height:
            return False
        
        cell = self.board[y][x]
        return cell == ' ' or cell == vehicle_id
    
    def canMoveVehicle(self, vehicle, direction):
        """Check if vehicle can move in given direction"""
        x, y = vehicle['x'], vehicle['y']
        orientation = vehicle['orientation']
        length = vehicle['length']
        
        if orientation == 'H':  
            if direction == 'left':
                return self.isValidPosition(x - 1, y, vehicle['id'])
            elif direction == 'right':
                return self.isValidPosition(x + length, y, vehicle['id'])
        else:  
            if direction == 'up':
                return self.isValidPosition(x, y - 1, vehicle['id'])
            elif direction == 'down':
                return self.isValidPosition(x, y + length, vehicle['id'])
        
        return False
    
    def moveVehicle(self, vehicle_id, direction):
        
        new_puzzle = deepcopy(self)
        
        
        vehicle_idx = None
        for i, vehicle in enumerate(new_puzzle.vehicles):
            if vehicle['id'] == vehicle_id:
                vehicle_idx = i
                break
        
        if vehicle_idx is None:
            return None
        
        vehicle = new_puzzle.vehicles[vehicle_idx]
        
        
        if vehicle['orientation'] == 'H':
            if direction == 'left':
                new_puzzle.vehicles[vehicle_idx]['x'] -= 1
            elif direction == 'right':
                new_puzzle.vehicles[vehicle_idx]['x'] += 1
        else:  
            if direction == 'up':
                new_puzzle.vehicles[vehicle_idx]['y'] -= 1
            elif direction == 'down':
                new_puzzle.vehicles[vehicle_idx]['y'] += 1
        
        new_puzzle.setBoard()
        return new_puzzle
    
    def successorFunction(self):
        successors = []
        for vehicle in self.vehicles:
            vehicle_id = vehicle['id']
            orientation = vehicle['orientation']
            
            if orientation == 'H':  
                directions = ['left', 'right']
            else:  
                directions = ['up', 'down']
            
            for direction in directions:
                if self.canMoveVehicle(vehicle, direction):
                    new_state = self.moveVehicle(vehicle_id, direction)
                    if new_state:
                        action = (vehicle_id, direction)
                        successors.append((action, new_state))
        
        return successors
    
    def getStateTuple(self):
        sorted_vehicles = sorted(self.vehicles, key=lambda v: v['id'])
        vehicle_positions = tuple((v['id'], v['x'], v['y']) for v in sorted_vehicles)
        
        return vehicle_positions

    def __eq__(self, other):
        if not isinstance(other, RushHourPuzzle):
            return NotImplemented
        return self.getStateTuple() == other.getStateTuple()

    def __hash__(self):
        return hash(self.getStateTuple())