import tkinter as tk
from gui import MFC_GUI
from controller import Controller

def main():
    
    root = tk.Tk()
    
    # istanziamento della GUI
    app_gui = MFC_GUI(root)
    
    # istanzia il Controller e collega le dipendenze
    # il Controller creerà al suo interno Logger, Acquisition e IoT
    app_controller = Controller(gui_ref=app_gui)
    
    # collega il controller alla GUI (per i comandi utente)
    app_gui.set_controller(app_controller)
    
    # avvia il main loop grafico
    print("[Main] Sistema avviato. In attesa utente...")
    root.mainloop()
    
    # chiusura
    app_controller.stop_monitoring()
    print("[Main] Uscita.")

if __name__ == "__main__":
    main()