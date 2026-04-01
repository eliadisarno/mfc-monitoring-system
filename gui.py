import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class MFC_GUI:
    
    def __init__(self, root):
        self.root = root
        self.root.title("MFC Monitoring System - Dashboard")
        self.root.geometry("680x880") 
       
        self.controller = None 
        self.cell_widgets = {} 
        
        self.style = ttk.Style()
        
        # stile standard per i bottoni di controllo (Avvia, Esporta)
        self.style.configure("Control.TButton", font=("Arial", 12), padding=10)
        
        #stile tasto rosso STOP
        self.style.configure("Stop.TButton", 
                             font=("Arial", 12), 
                             padding=10, 
                             foreground="red")
        
        
        self.style.map("Stop.TButton",
            foreground=[('disabled', 'gray'), ('active', 'darkred')]
        )
        
        self._init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def _init_ui(self):
        
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        COLUMNS = 2
        for i in range(1, 11): 
            row = (i-1) // COLUMNS
            col = (i-1) % COLUMNS
            
            frame = ttk.LabelFrame(main_frame, text=f"CELLA {i}")
            frame.grid(row=row, column=col, sticky="nsew", padx=4, pady=4)
            
            data_frame = ttk.Frame(frame)
            data_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=2)

            lbl_v = ttk.Label(data_frame, text="V: 0.000 V")
            lbl_v.pack(anchor="w")
            
            lbl_p = ttk.Label(data_frame, text="P: 0.000 mW")
            lbl_p.pack(anchor="w")

            state_frame = ttk.Frame(data_frame)
            state_frame.pack(fill=tk.X, pady=2)
            
            lbl_state = ttk.Label(state_frame, text="Stato: --", width=12)
            lbl_state.pack(side=tk.LEFT)
            
            led_canvas = tk.Canvas(state_frame, width=20, height=20, highlightthickness=0)
            led_canvas.pack(side=tk.RIGHT)
            led_id = led_canvas.create_oval(4, 4, 16, 16, fill="gray", outline="#999999")

            btn_toggle = ttk.Button(frame, text="Spegni", command=lambda cid=i: self._on_toggle(cid))
            btn_toggle.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)
            
            self.cell_widgets[i] = {
                "v": lbl_v, "p": lbl_p, "s": lbl_state,
                "btn": btn_toggle, "led_canvas": led_canvas, "led_id": led_id
            }
            
        for c in range(COLUMNS): main_frame.columnconfigure(c, weight=1)
        for r in range(5): main_frame.rowconfigure(r, weight=1)

       
        footer_frame = ttk.Frame(self.root, padding=6, relief=tk.GROOVE)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.btn_start = ttk.Button(footer_frame, text="Avvia Monitoraggio", 
                                    style="Control.TButton", command=self._on_start)
        self.btn_start.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        
        self.btn_stop = ttk.Button(footer_frame, text="STOP", 
                                   style="Stop.TButton", # <--- Stile Rosso
                                   command=self._on_stop, state=tk.DISABLED)
        self.btn_stop.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
        
        self.btn_export = ttk.Button(footer_frame, text="Esporta CSV", 
                                     style="Control.TButton", command=self._on_export)
        self.btn_export.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

    
    def _on_start(self):
        if self.controller:
            self.controller.start_monitoring()
            self.btn_start.config(state=tk.DISABLED)
            self.btn_stop.config(state=tk.NORMAL)

    def _on_stop(self):
        if self.controller:
            self.controller.stop_monitoring()
            self.btn_start.config(state=tk.NORMAL)
            self.btn_stop.config(state=tk.DISABLED)

    def _on_export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if path and self.controller:
            if self.controller.export_data(path):
                messagebox.showinfo("Export", "Dati esportati correttamente!")
            else:
                messagebox.showerror("Errore", "Errore durante l'esportazione.")

    def _on_toggle(self, cell_id):
        if not self.controller: return
        btn = self.cell_widgets[cell_id]["btn"]
        action_on = "Accendi" in btn.cget("text")
        self.controller.force_cell_state(cell_id, action_on=action_on)

    def update_display_callback(self, cells):
        self.root.after(0, self._update_gui_thread_safe, cells)

    def _update_gui_thread_safe(self, cells):
        for cell in cells:
            if cell.id not in self.cell_widgets: continue
            w = self.cell_widgets[cell.id]
            data = cell.get_status_dict()
            
            w["v"].config(text=f"V: {data['voltage']:.3f} V")
            w["p"].config(text=f"P: {data['power']:.3f} mW")
            
            state_str = data['state']
            w["s"].config(text=state_str)
            
            led_color, text_color, btn_txt = "gray", "black", "Spegni"
            
            if state_str == "NORMAL":
                led_color, text_color = "#32CD32", "green"
            elif state_str == "WARNING":
                led_color, text_color = "#FFD700", "#DAA520"
            elif state_str == "CRITICAL":
                led_color, text_color, btn_txt = "#FF4500", "red", "Accendi (Reset)"
            elif state_str == "MANUAL_OFF":
                led_color, text_color, btn_txt = "#800000", "gray", "Accendi"

            w["s"].config(foreground=text_color)
            w["led_canvas"].itemconfig(w["led_id"], fill=led_color)
            if w["btn"].cget("text") != btn_txt:
                w["btn"].config(text=btn_txt)

    def show_alert(self, msg):
        self.root.after(0, lambda: messagebox.showwarning("Allarme MFC", msg))