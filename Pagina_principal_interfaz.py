# Nombre del archivo: Pagina_principal_interfaz.py

import tkinter as tk
from tkinter import ttk
from Pagina_principal_logica import LogicaPrincipal

class AppInterfaz(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("Mosaico de Graduados - Ingeniería Multimedia")
        self.geometry("1200x800") # Aumentamos el tamaño inicial para acomodar más elementos
        self.minsize(900, 600) # Aumentamos el tamaño mínimo

        # Frame Contenedor Principal (para la Scrollbar y Canvas)
        frame_principal = tk.Frame(self)
        frame_principal.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.canvas_scroll = tk.Canvas(frame_principal, highlightthickness=0)
        self.canvas_scroll.config(bg="#000033") 

        self.scrollbar = ttk.Scrollbar(frame_principal, orient="vertical", command=self.canvas_scroll.yview)
        self.canvas_scroll.configure(yscrollcommand=self.scrollbar.set)
        
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas_scroll.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.bind("<Configure>", self.on_window_resize)
        self.bind_all("<MouseWheel>", self.on_mousewheel)

        # --- Elementos estáticos que la lógica controlará ---
        # Mantener referencias para que Python no las borre
        self.logo_universidad_tk = None
        self.pato_mascota_tk = None

        # --- Inicializar la Lógica ---
        # Le pasamos esta instancia de la interfaz a la lógica
        self.logica = LogicaPrincipal(self)
        
        # --- Dibujar todos los elementos al inicio ---
        self.dibujar_fondo()
        self.logica.actualizar_diseno_completo() # Nueva función en lógica

    def on_window_resize(self, event=None):
        """Se llama cuando la ventana cambia de tamaño."""
        if event.widget == self:
            self.dibujar_fondo()
            self.logica.actualizar_diseno_completo()

    def on_mousewheel(self, event):
        """Permite hacer scroll con la rueda del ratón."""
        self.canvas_scroll.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def dibujar_fondo(self):
        """Dibuja el fondo diagonal amarillo, azul y la línea blanca."""
        self.canvas_scroll.delete("fondo")
        
        width = self.canvas_scroll.winfo_width()
        height = self.canvas_scroll.winfo_height()
        
        if width == 1 or height == 1:
             width = self.winfo_width()
             height = self.winfo_height()

        self.canvas_scroll.create_polygon(
            0, 0, width, 0, 0, height,
            fill="#FFC700",
            tags="fondo"
        )
        
        self.canvas_scroll.create_polygon(
            width, 0, width, height, 0, height,
            fill="#000033",
            tags="fondo"
        )
        
        self.canvas_scroll.create_line(
            0, height, width, 0,
            fill="white",
            width=5,
            tags="fondo"
        )
        
        self.canvas_scroll.lower("fondo")

# --- Bloque para ejecutar la aplicación ---
if __name__ == "__main__":
    app = AppInterfaz()
    app.mainloop()