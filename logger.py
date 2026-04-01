import csv
import os

class Logger:

    def __init__(self, file_path="mfc_log.csv"):
        self.file_path = file_path
        self._init_log_file()

    def _init_log_file(self):

        if not os.path.exists(self.file_path):
           
            with open(self.file_path, mode='w', newline='') as file:
                writer = csv.writer(file, delimiter=';')
                writer.writerow(["Timestamp", "Cell_ID", "Voltage_V", "Current_mA", "Power_mW", "State", "Relay"])

    def _format_ita(self, value):
        return str(value).replace('.', ',')

    def log_data(self, timestamp, cells):
        # Salvataggio automatico ciclo per ciclo
        try:
            with open(self.file_path, mode='a', newline='') as file:
                writer = csv.writer(file, delimiter=';')
                for cell in cells:
                    data = cell.get_status_dict()
                    
                    # Convertiamo i numeri in stringhe con la VIRGOLA
                    v_ita = self._format_ita(data['voltage'])
                    i_ita = self._format_ita(data['current'])
                    p_ita = self._format_ita(data['power'])

                    writer.writerow([
                        timestamp,
                        data['id'],
                        v_ita, 
                        i_ita, 
                        p_ita, 
                        data['state'],
                        data['relay']
                    ])
        except Exception as e:
            print(f"[Logger Error] Impossibile scrivere log: {e}")

    def export_csv(self, destination_path, history_data):
        """Esportazione manuale su richiesta dell'utente."""
        try:
            with open(destination_path, mode='w', newline='') as file:
                writer = csv.writer(file, delimiter=';')
                writer.writerow(["Timestamp", "Cell_ID", "Voltage_V", "Current_mA", "Power_mW", "State", "Relay"])
                
                for record in history_data:
                
                    v_ita = self._format_ita(record['voltage'])
                    i_ita = self._format_ita(record['current'])
                    p_ita = self._format_ita(record['power'])

                    writer.writerow([
                        record['timestamp'],
                        record['id'],
                        v_ita,
                        i_ita,
                        p_ita,
                        record['state'],
                        record['relay']
                    ])
            return True
        except Exception as e:
            print(f"[Logger Error] Export fallito: {e}")
            return False