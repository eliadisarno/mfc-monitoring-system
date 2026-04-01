import random

class AcquisitionManager:

    def __init__(self, mode="SIMULATION"):
        self.mode = mode
        self._relays_hardware_state = {} 

    def init_hardware(self):
        print(f"[Acquisition] Hardware inizializzato in modalità: {self.mode}")
        for i in range(1, 11):
            self._relays_hardware_state[i] = True

    def read_cell_data(self, cell_id, is_relay_closed):
  
        if self.mode == "SIMULATION":
            return self._generate_simulated_values(cell_id, is_relay_closed)
        else:
            return 0.0, 0.0

    def set_relay_state(self, cell_id, state_closed):

        self._relays_hardware_state[cell_id] = state_closed
        action = "CHIUSO (ON)" if state_closed else "APERTO (OFF - Isolata)"


    def set_led_color(self, cell_id, color):
        
        pass

    def _generate_simulated_values(self, cell_id, is_relay_closed):

        if not is_relay_closed:
            return 0.0, 0.0  
        
        voltage = random.uniform(0.35, 0.65)
        
        """
        # scommentare questo blocco per testare un malfunzionamento sotto soglia per la Cella 1
        if cell_id == 1:
            return 0.0005, 0.0  # Voltaggio bassissimo (< 0.001) -> Scatena WARNING poi CRITICAL
        voltage = random.uniform(0.35, 0.65)
        """

        """
        # scommentare questo blocco per simulare un malfunzionamento casuale per la Cella 3, in maniera realistica al 50%
        if cell_id == 3 and random.random() < 0.5: # 50% probabilità di crollo
            voltage = 0.0001 
        """

        current = (voltage / 100.0) * 1000  # mA
        
        return voltage, current