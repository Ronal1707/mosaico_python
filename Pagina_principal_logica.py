# Nombre del archivo: Pagina_principal_logica.py

import os
import tkinter as tk
from PIL import Image, ImageTk
import random

# --- Constantes ---
CARPETA_IMAGENES = "imagenes"
FORMATOS_SOPORTADOS = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')

NOMBRE_LOGO_UNIVERSIDAD = "logo_universidad.png"
NOMBRE_PATO_MASCOTA = "pato_mascota.png"
NOMBRE_IMAGEN_RAYO = "Rayo.png" # <--- NUEVA CONSTANTE PARA TU IMAGEN DE RAYO

PADDING_GENERAL = 20  # Un padding general para los bordes
ESPACIO_ENTRE_FOTOS = 10 # Espacio entre fotos
COLUMNAS_DESEADAS_POR_LADO = 3 # Constante para controlar las columnas

class LogicaPrincipal:
    
    def __init__(self, interfaz):
        self.interfaz = interfaz
        self.canvas_imagenes = interfaz.canvas_scroll
        
        self._referencias_imagenes_graduados = []
        self._referencia_logo = None
        self._referencia_pato = None
        
        # --- NUEVA REFERENCIA PARA LA IMAGEN DEL RAYO ---
        self._referencia_rayo = None 
        
        self._posiciones_botones = []
        
        if not os.path.exists(CARPETA_IMAGENES):
            print(f"Advertencia: No se encontró la carpeta '{CARPETA_IMAGENES}'. Creándola...")
            os.makedirs(CARPETA_IMAGENES)
            
        # --- Precargar la imagen del rayo una sola vez al inicio ---
        self._cargar_imagen_rayo()

        self.interfaz.after(3000, self._ciclo_efecto_trueno)

    def _cargar_imagen_rayo(self):
        """Carga y redimensiona la imagen del rayo."""
        ruta_rayo = os.path.join(CARPETA_IMAGENES, NOMBRE_IMAGEN_RAYO)
        if not os.path.exists(ruta_rayo):
            print(f"Advertencia: No se encontró la imagen del rayo en '{ruta_rayo}'.")
            return

        try:
            img_pil = Image.open(ruta_rayo)
            # Reducimos a un tamaño pequeño, por ejemplo, 40x40 píxeles
            target_size = (40, 40) 
            img_pil = img_pil.resize(target_size, Image.Resampling.LANCZOS)
            self._referencia_rayo = ImageTk.PhotoImage(img_pil)
        except Exception as e:
            print(f"Error al cargar o redimensionar la imagen del rayo: {e}")
            self._referencia_rayo = None

    def cargar_rutas_imagenes_graduados(self):
        """Escanea la carpeta 'imagenes' y devuelve una lista de rutas de graduados."""
        rutas = []
        try:
            for archivo in os.listdir(CARPETA_IMAGENES):
                if archivo.lower().endswith(FORMATOS_SOPORTADOS) and \
                   archivo.lower() not in [NOMBRE_LOGO_UNIVERSIDAD.lower(), 
                                           NOMBRE_PATO_MASCOTA.lower(), 
                                           NOMBRE_IMAGEN_RAYO.lower()]: # Excluir también el rayo
                    ruta_completa = os.path.join(CARPETA_IMAGENES, archivo)
                    rutas.append(ruta_completa)
        except FileNotFoundError:
            print(f"Error: La carpeta '{CARPETA_IMAGENES}' no existe.")
            return []
        
        rutas.sort()
        return rutas

    def actualizar_diseno_completo(self):
        """
        Función principal que orquesta el dibujo de todos los elementos
        en el orden correcto para calcular las posiciones.
        """
        self.interfaz.update_idletasks()
        
        # Limpiamos el trueno y las posiciones antes de borrar todo
        self.canvas_imagenes.delete("efecto_trueno") # Ahora borrará el item de imagen del rayo
        self._posiciones_botones.clear()
        
        self.canvas_imagenes.delete("all_elements")

        width = self.canvas_imagenes.winfo_width()
        height = self.canvas_imagenes.winfo_height()

        if width <= 1 or height <= 1:
            width = self.interfaz.winfo_width()
            height = self.interfaz.winfo_height()
            
        logo_bbox = self._dibujar_logo_universidad(width, height)
        texto_bbox = self._dibujar_texto_graduados(width, height)
        pato_bbox = self._dibujar_pato_mascota(width, height)

        y_start_mosaico = max(logo_bbox[3], texto_bbox[3]) + PADDING_GENERAL
        
        self._dibujar_mosaico_graduados(width, height, y_start_mosaico, pato_bbox)

        self.interfaz.update_idletasks()
        bbox = self.canvas_imagenes.bbox("all_elements")
        if bbox:
            bbox_list = list(bbox)
            bbox_list[2] += PADDING_GENERAL 
            bbox_list[3] += PADDING_GENERAL 
            self.canvas_imagenes.configure(scrollregion=tuple(bbox_list))
        else:
            self.canvas_imagenes.configure(scrollregion=(0, 0, 0, 0))


    def _dibujar_logo_universidad(self, canvas_width, canvas_height):
        ruta_logo = os.path.join(CARPETA_IMAGENES, NOMBRE_LOGO_UNIVERSIDAD)
        if not os.path.exists(ruta_logo):
            return (0, 0, 0, 0)
        try:
            img_pil = Image.open(ruta_logo)
            target_width = int(canvas_width * 0.08)
            target_width = max(30, min(100, target_width))
            aspect_ratio = img_pil.width / img_pil.height
            target_height = int(target_width / aspect_ratio)
            img_pil = img_pil.resize((target_width, target_height), Image.Resampling.LANCZOS)
            self._referencia_logo = ImageTk.PhotoImage(img_pil)
            x_pos = PADDING_GENERAL
            y_pos = PADDING_GENERAL
            self.canvas_imagenes.create_image(
                x_pos, y_pos,
                anchor="nw",
                image=self._referencia_logo,
                tags=("all_elements", "logo")
            )
            return (x_pos, y_pos, x_pos + target_width, y_pos + target_height)
        except Exception as e:
            print(f"Error al cargar o dibujar el logo: {e}")
            return (0, 0, 0, 0)

    def _dibujar_texto_graduados(self, canvas_width, canvas_height):
        texto = "Graduados Diseño 3\nIngeniería en multimedia\nUMNG"
        box_width = int(canvas_width * 0.35)
        box_width = max(250, min(450, box_width))
        x_pos_rect = canvas_width - PADDING_GENERAL - box_width
        y_pos_rect = PADDING_GENERAL
        text_frame = tk.Frame(self.canvas_imagenes, bg="#C0392B", bd=0, relief="flat", padx=10, pady=10)
        label_text = tk.Label(
            text_frame,
            text=texto,
            fg="white",
            bg="#C0392B",
            font=("Arial", int(box_width * 0.055), "bold"),
            justify=tk.CENTER
        )
        label_text.pack(expand=True, fill=tk.BOTH)
        self.interfaz.update_idletasks()
        box_height = text_frame.winfo_height()
        self.canvas_imagenes.create_window(
            x_pos_rect, y_pos_rect,
            anchor="nw",
            window=text_frame,
            tags=("all_elements", "texto_graduados"),
            width=box_width
        )
        return (x_pos_rect, y_pos_rect, x_pos_rect + box_width, y_pos_rect + box_height)

    def _dibujar_pato_mascota(self, canvas_width, canvas_height):
        ruta_pato = os.path.join(CARPETA_IMAGENES, NOMBRE_PATO_MASCOTA)
        if not os.path.exists(ruta_pato):
            return (canvas_width/2, canvas_height/2, canvas_width/2, canvas_height/2)
        try:
            img_pil = Image.open(ruta_pato)
            target_width = int(canvas_width * 0.35)
            target_width = max(200, min(550, target_width))
            aspect_ratio = img_pil.width / img_pil.height
            target_height = int(target_width / aspect_ratio)
            img_pil = img_pil.resize((target_width, target_height), Image.Resampling.LANCZOS)
            self._referencia_pato = ImageTk.PhotoImage(img_pil)
            x_pos = canvas_width / 2
            y_pos = canvas_height * 0.55
            self.canvas_imagenes.create_image(
                x_pos, y_pos,
                anchor="center",
                image=self._referencia_pato,
                tags=("all_elements", "pato")
            )
            x1 = x_pos - (target_width / 2)
            y1 = y_pos - (target_height / 2)
            x2 = x_pos + (target_width / 2)
            y2 = y_pos + (target_height / 2)
            return (x1, y1, x2, y2)
        except Exception as e:
            print(f"Error al cargar o dibujar el pato: {e}")
            return (canvas_width/2, canvas_height/2, canvas_width/2, canvas_height/2)

    def _dibujar_mosaico_graduados(self, canvas_width, canvas_height, y_start_mosaico, pato_bbox):
        """
        Dibuja el mosaico de graduados usando create_image y tag_bind.
        """
        rutas_imagenes = self.cargar_rutas_imagenes_graduados()
        if not rutas_imagenes:
            return

        ancho_disponible_izq = pato_bbox[0] - PADDING_GENERAL
        ancho_disponible_der = canvas_width - pato_bbox[2] - PADDING_GENERAL

        columnas_deseadas = COLUMNAS_DESEADAS_POR_LADO

        if columnas_deseadas > 0:
            espacio_total_fotos_izq = ancho_disponible_izq - (PADDING_GENERAL * 2)
            tamano_lado_izq = int((espacio_total_fotos_izq - (columnas_deseadas - 1) * ESPACIO_ENTRE_FOTOS) / columnas_deseadas)
            espacio_total_fotos_der = ancho_disponible_der - (PADDING_GENERAL * 2)
            tamano_lado_der = int((espacio_total_fotos_der - (columnas_deseadas - 1) * ESPACIO_ENTRE_FOTOS) / columnas_deseadas)
            tamano_lado_final = min(tamano_lado_izq, tamano_lado_der)
        else:
            tamano_lado_final = 0

        tamano_lado_final = max(80, min(150, tamano_lado_final))
        TAMANO_MINIATURA = (tamano_lado_final, tamano_lado_final)
        
        if TAMANO_MINIATURA[0] <= 0:
            return

        columnas_izq = COLUMNAS_DESEADAS_POR_LADO
        columnas_der = COLUMNAS_DESEADAS_POR_LADO
        total_columnas = columnas_izq + columnas_der

        if total_columnas == 0:
            return

        num_fotos = len(rutas_imagenes)
        num_fotos_izq = num_fotos // 2
        fotos_izq = rutas_imagenes[:num_fotos_izq]
        fotos_der = rutas_imagenes[num_fotos_izq:]
        
        def crear_foto_clicable(ruta, x_pos, y_pos):
            try:
                img_pil = Image.open(ruta)
                img_pil.thumbnail(TAMANO_MINIATURA, Image.Resampling.LANCZOS)
                img_tk = ImageTk.PhotoImage(img_pil)
                self._referencias_imagenes_graduados.append(img_tk)
                
                tag_item = f"foto_{hash(ruta)}"
                
                self.canvas_imagenes.create_image(
                    x_pos, y_pos, 
                    anchor="nw", 
                    image=img_tk, 
                    tags=("all_elements", "imagen_boton", tag_item)
                )
                
                self.canvas_imagenes.tag_bind(
                    tag_item, 
                    "<Button-1>", 
                    lambda e, r=ruta: self.on_image_click(r)
                )
                
                self.canvas_imagenes.tag_bind(
                    tag_item,
                    "<Enter>",
                    lambda e: self.canvas_imagenes.config(cursor="hand2")
                )
                self.canvas_imagenes.tag_bind(
                    tag_item,
                    "<Leave>",
                    lambda e: self.canvas_imagenes.config(cursor="")
                )
                
                # Guardamos la posición y tamaño de la imagen para el efecto de rayo
                bbox_imagen = (x_pos, y_pos, x_pos + TAMANO_MINIATURA[0], y_pos + TAMANO_MINIATURA[1])
                self._posiciones_botones.append(bbox_imagen)
                
            except Exception as e:
                print(f"Error al cargar la imagen {ruta}: {e}")

        # --- Dibuja fotos del lado izquierdo ---
        fila_actual_izq = 0
        col_actual_izq = 0
        for ruta in fotos_izq:
            x_pos = PADDING_GENERAL + col_actual_izq * (TAMANO_MINIATURA[0] + ESPACIO_ENTRE_FOTOS)
            y_pos = y_start_mosaico + fila_actual_izq * (TAMANO_MINIATURA[1] + ESPACIO_ENTRE_FOTOS)
            crear_foto_clicable(ruta, x_pos, y_pos)
            
            col_actual_izq += 1
            if col_actual_izq >= columnas_izq:
                col_actual_izq = 0
                fila_actual_izq += 1

        # --- Dibuja fotos del lado derecho ---
        fila_actual_der = 0
        col_actual_der = 0
        x_pos_inicio_der = pato_bbox[2] + ESPACIO_ENTRE_FOTOS
        
        for ruta in fotos_der:
            x_pos = x_pos_inicio_der + col_actual_der * (TAMANO_MINIATURA[0] + ESPACIO_ENTRE_FOTOS)
            y_pos = y_start_mosaico + fila_actual_der * (TAMANO_MINIATURA[1] + ESPACIO_ENTRE_FOTOS)
            crear_foto_clicable(ruta, x_pos, y_pos)
            
            col_actual_der += 1
            if col_actual_der >= columnas_der:
                col_actual_der = 0
                fila_actual_der += 1

    def on_image_click(self, ruta_imagen):
        """
        Esta es la acción que se ejecuta al hacer clic en una imagen.
        """
        print(f"--- Clic en la imagen ---")
        print(f"Ruta: {ruta_imagen}")
        print("Aquí se abriría la nueva ventana con la foto en grande y el texto.")
        
    
    # --- FUNCIONES DEL EFECTO DE RAYO ---
    
    def _ciclo_efecto_trueno(self):
        """Controla el ciclo de mostrar, ocultar y re-programar el efecto."""
        # Solo mostrar si tenemos la imagen del rayo cargada
        if self._referencia_rayo:
            self._mostrar_rayo_aleatorio()
            self.interfaz.after(500, self._ocultar_rayo) # Ocultar después de 0.5 segundos
        
        tiempo_espera = random.randint(3000, 5000) # Esperar entre 3 y 5 segundos
        self.interfaz.after(tiempo_espera, self._ciclo_efecto_trueno)

    def _mostrar_rayo_aleatorio(self):
        """Dibuja la imagen del rayo sobre la esquina inferior derecha de una foto aleatoria."""
        self._ocultar_rayo() # Asegurarse de que no haya otro rayo

        if not self._posiciones_botones or not self._referencia_rayo:
            return

        # 1. Elegir una posición de foto aleatoria
        bbox_aleatorio = random.choice(self._posiciones_botones)
        x1_foto, y1_foto, x2_foto, y2_foto = bbox_aleatorio
        
        # Calcular la posición para la esquina inferior derecha de la foto
        # El anchor por defecto de create_image es center, pero lo podemos ajustar a SE (South-East)
        # o calcularlo manualmente si queremos NW. Aquí calcularemos NW
        ancho_rayo = self._referencia_rayo.width()
        alto_rayo = self._referencia_rayo.height()

        # Posicionar el rayo para que su esquina superior izquierda esté en
        # (x2_foto - ancho_rayo, y2_foto - alto_rayo)
        x_pos_rayo = x2_foto - ancho_rayo 
        y_pos_rayo = y2_foto - alto_rayo
        
        # Opcional: añadir un pequeño margen si quieres que no esté pegado al borde
        margin = 5
        x_pos_rayo -= margin
        y_pos_rayo -= margin


        # 2. Dibujar la imagen del rayo en el canvas
        self.canvas_imagenes.create_image(
            x_pos_rayo, y_pos_rayo, 
            anchor="nw",  # Ancla superior izquierda
            image=self._referencia_rayo, 
            tags="efecto_trueno" # Mismo tag para borrarlo fácilmente
        )
        
        # Asegurarse de que la imagen del rayo esté encima de todo
        self.canvas_imagenes.tag_raise("efecto_trueno")

    def _ocultar_rayo(self):
        """Borra la imagen del rayo del canvas."""
        self.canvas_imagenes.delete("efecto_trueno")