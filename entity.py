import time
from enum import Enum


class CellState(Enum):
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    MANUAL_OFF = "MANUAL_OFF"

class Cell:

    def __init__(self, cell_id):
        self.id = cell_id
        
        # Dati fisici
        self.voltage = 0.0
        self.current = 0.0
        self.power = 0.0
        
        
        self.state = CellState.NORMAL
        self.is_relay_closed = True  
        
        
        self.n_persist = 0          # Contatore persistenza errore
        self.last_critical_time = 0 # Timestamp per il Retry Timer (300s)

    def update_measurements(self, v, i):
        
        self.voltage = v
        self.current = i
        self.power = v * i  # Calcolo P = V * I

    def set_state(self, new_state):
        
        self.state = new_state
        
    def get_status_dict(self):
    
        return {
            "id": self.id,
            "voltage": round(self.voltage, 3),
            "current": round(self.current, 3),
            "power": round(self.power, 3),
            "state": self.state.value,
            "relay": "CLOSED" if self.is_relay_closed else "OPEN"
        }