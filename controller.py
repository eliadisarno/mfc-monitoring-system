import time
import threading
from entity import Cell, CellState
from logger import Logger
from acquisition import AcquisitionManager
from iot_adapter import IoTAdapter

class Controller:
    
    def __init__(self, gui_ref=None):
        # Parametri Configurazione
        self.t_sample = 1.0       # Secondi
        self.p_cell_min = 0.001   # Soglia Potenza Minima 
        self.n_persist_limit = 5  # Cicli per confermare guasto
        self.retry_time = 300     # 300s per auto-retry
        
        self.running = False
        self.gui = gui_ref       
        
        # Inizializzazione Moduli
        self.logger = Logger()
        self.acquisition = AcquisitionManager()
        self.iot = IoTAdapter()
        
        # Inizializzazione Celle 
        self.cells = [Cell(i) for i in range(1, 11)]
        
        # Setup iniziale
        self.acquisition.init_hardware()
        self.iot.connect()

    def start_monitoring(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._run_loop, daemon=True)
            self.thread.start()
            print("[Controller] Monitoraggio Avviato.")

    def stop_monitoring(self):
        self.running = False
        print("[Controller] Monitoraggio Arrestato.")

    def _run_loop(self):
        while self.running:
            start_time = time.time()
            
            self.sample_cycle()
            
            
            elapsed = time.time() - start_time
            sleep_time = max(0, self.t_sample - elapsed)
            time.sleep(sleep_time)

    def sample_cycle(self):
        
        log_buffer = [] 
        
        for cell in self.cells:
            
            v, i = self.acquisition.read_cell_data(cell.id, cell.is_relay_closed)
            cell.update_measurements(v, i)
            
            self.check_thresholds(cell)
            
            self._sync_hardware(cell)
            
            log_buffer.append(cell)

    
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        self.logger.log_data(timestamp, self.cells)
        self.iot.send_telemetry({"ts": timestamp, "data": [c.get_status_dict() for c in self.cells]})
        
        if self.gui:
            self.gui.update_display_callback(self.cells)

    def check_thresholds(self, cell):

        now = time.time()

        if cell.state == CellState.MANUAL_OFF:
            return

        # Controllo Soglie 
        if cell.power < self.p_cell_min and cell.is_relay_closed:
            # Se la potenza è bassa -> Entra in WARNING
            if cell.state == CellState.NORMAL:
                cell.set_state(CellState.WARNING)
                cell.n_persist = 1
            elif cell.state == CellState.WARNING:
                cell.n_persist += 1
                
                
                if cell.n_persist >= self.n_persist_limit:
                    # Transizione a CRITICAL
                    cell.set_state(CellState.CRITICAL)
                    cell.last_critical_time = now
            
                    cell.is_relay_closed = False 
                    if self.gui: self.gui.show_alert(f"Cella {cell.id} CRITICA! Isolata.")

        else:
            
            if cell.state == CellState.WARNING:
                cell.set_state(CellState.NORMAL)
                cell.n_persist = 0

        # Logica Auto-Retry (Critical -> Normal dopo 300s)
        if cell.state == CellState.CRITICAL:
            if (now - cell.last_critical_time) > self.retry_time:
                print(f"[Controller] Auto-Retry Cella {cell.id}")
                cell.set_state(CellState.NORMAL)
                cell.is_relay_closed = True # Prova a riaccendere
                cell.n_persist = 0

    def _sync_hardware(self, cell):
        
        # Sincronizza Relè
        self.acquisition.set_relay_state(cell.id, cell.is_relay_closed)
        
        # Sincronizza LED
        if cell.state == CellState.NORMAL:
            self.acquisition.set_led_color(cell.id, "GREEN")
        elif cell.state == CellState.CRITICAL:
            self.acquisition.set_led_color(cell.id, "RED")
        else:
            self.acquisition.set_led_color(cell.id, "YELLOW")

    def force_cell_state(self, cell_id, action_on):
   
        cell = self.cells[cell_id - 1] 
        
        if action_on:
            cell.set_state(CellState.NORMAL)
            cell.is_relay_closed = True
            cell.n_persist = 0
            print(f"[Controller] Manual ON Cella {cell_id}")
        else:
            cell.set_state(CellState.MANUAL_OFF)
            cell.is_relay_closed = False
            print(f"[Controller] Manual OFF Cella {cell_id}")
            
        self._sync_hardware(cell)
        self.sample_cycle() 

    def export_data(self, path):
 
        current_ts = time.strftime("%Y-%m-%d %H:%M:%S")
        
        export_list = []
        for c in self.cells:
            data = c.get_status_dict()
            data['timestamp'] = current_ts  
            export_list.append(data)
            
        return self.logger.export_csv(path, export_list)