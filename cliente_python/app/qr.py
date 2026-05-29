import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import cv2
import api_client


class QRWindow:
    def __init__(self, root, usuario):
        self.root = root
        self.usuario = usuario
        self.id_libro_actual = None
        self.libro_actual = None

        self.ventana = tk.Toplevel(self.root)
        self.ventana.title("Gestión mediante códigos QR")
        self.ventana.geometry("750x520")
        self.ventana.resizable(False, False)

        self.crear_interfaz()

    def crear_interfaz(self):
        frame = tk.Frame(self.ventana, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Gestión mediante códigos QR",
            font=("Arial", 16, "bold")
        ).pack(pady=5)

        info = (
            "Escanea el QR de un libro para consultar su información, "
            "registrar un préstamo o registrar una devolución."
        )

        tk.Label(
            frame,
            text=info,
            wraplength=650,
            justify="center"
        ).pack(pady=10)

        botones_qr_frame = tk.Frame(frame)
        botones_qr_frame.pack(pady=10)

        tk.Button(
            botones_qr_frame,
            text="Leer QR con webcam",
            width=22,
            command=self.leer_qr_webcam
        ).pack(side="left", padx=8)

        tk.Button(
            botones_qr_frame,
            text="Leer QR desde imagen",
            width=22,
            command=self.leer_qr_imagen
        ).pack(side="left", padx=8)

        resultado_frame = tk.LabelFrame(
            frame,
            text="Libro escaneado",
            padx=15,
            pady=15
        )
        resultado_frame.pack(fill="x", pady=15)

        self.resultado_label = tk.Label(
            resultado_frame,
            text="Todavía no se ha leído ningún QR.",
            justify="left",
            anchor="w"
        )
        self.resultado_label.pack(fill="x")

        acciones_frame = tk.LabelFrame(
            frame,
            text="Acciones mediante QR",
            padx=15,
            pady=15
        )
        acciones_frame.pack(fill="x", pady=10)

        tk.Button(
            acciones_frame,
            text="Consultar información",
            width=22,
            command=self.consultar_libro_actual
        ).grid(row=0, column=0, padx=8, pady=8)

        tk.Button(
            acciones_frame,
            text="Registrar préstamo",
            width=22,
            command=self.registrar_prestamo_qr
        ).grid(row=0, column=1, padx=8, pady=8)

        tk.Button(
            acciones_frame,
            text="Registrar devolución",
            width=22,
            command=self.registrar_devolucion_qr
        ).grid(row=0, column=2, padx=8, pady=8)

        ayuda_frame = tk.LabelFrame(
            frame,
            text="Formato esperado del QR",
            padx=15,
            pady=10
        )
        ayuda_frame.pack(fill="x", pady=10)

        tk.Label(
            ayuda_frame,
            text="El QR debe contener un texto como: LIBRO:1",
            fg="gray"
        ).pack(anchor="w")

        tk.Button(
            frame,
            text="Cerrar",
            width=18,
            command=self.ventana.destroy
        ).pack(pady=15)

    def extraer_id_libro(self, texto_qr):
        if texto_qr is None:
            return None

        texto_qr = texto_qr.strip()

        if texto_qr.startswith("LIBRO:"):
            id_texto = texto_qr.replace("LIBRO:", "").strip()

            if id_texto.isdigit():
                return int(id_texto)

        # Alternativa: aceptar un QR que solo contenga el número
        if texto_qr.isdigit():
            return int(texto_qr)

        return None

    def procesar_texto_qr(self, texto_qr):
        id_libro = self.extraer_id_libro(texto_qr)

        if id_libro is None:
            messagebox.showerror(
                "QR inválido",
                "El código QR no tiene un formato válido. Debe ser algo como LIBRO:1"
            )
            return

        respuesta = api_client.obtener_libro_por_id(id_libro)

        if not respuesta.get("success"):
            self.id_libro_actual = None
            self.libro_actual = None
            self.resultado_label.config(
                text="No se pudo cargar el libro escaneado."
            )
            messagebox.showerror(
                "Error",
                respuesta.get("mensaje", "Libro no encontrado")
            )
            return

        self.id_libro_actual = id_libro
        self.libro_actual = respuesta.get("libro")

        self.mostrar_libro_actual()

    def mostrar_libro_actual(self):
        if self.libro_actual is None:
            self.resultado_label.config(
                text="Todavía no se ha leído ningún QR."
            )
            return

        disponible = "Sí" if str(self.libro_actual["disponible"]) == "1" else "No"

        texto = (
            f"ID: {self.libro_actual['id_libro']}\n"
            f"Título: {self.libro_actual['titulo']}\n"
            f"Autor: {self.libro_actual['autor']}\n"
            f"Año: {self.libro_actual['anio']}\n"
            f"Disponible: {disponible}"
        )

        self.resultado_label.config(text=texto)

    def leer_qr_webcam(self):
        detector = cv2.QRCodeDetector()
        camara = cv2.VideoCapture(0)

        if not camara.isOpened():
            messagebox.showerror(
                "Error",
                "No se pudo abrir la webcam"
            )
            return

        messagebox.showinfo(
            "Webcam",
            "Se abrirá la cámara. Enseña el QR y pulsa Q para cancelar si hace falta."
        )

        texto_detectado = None

        while True:
            correcto, frame = camara.read()

            if not correcto:
                break

            texto, puntos, _ = detector.detectAndDecode(frame)

            if texto:
                texto_detectado = texto
                break

            cv2.putText(
                frame,
                "Escanea el QR del libro - Pulsa Q para salir",
                (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 0),
                2
            )

            cv2.imshow("Lector QR - Biblioteca", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        camara.release()
        cv2.destroyAllWindows()

        if texto_detectado:
            self.procesar_texto_qr(texto_detectado)
        else:
            messagebox.showwarning(
                "Aviso",
                "No se detectó ningún código QR"
            )

    def leer_qr_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar imagen QR",
            filetypes=[
                ("Imágenes", "*.png *.jpg *.jpeg *.bmp"),
                ("Todos los archivos", "*.*")
            ]
        )

        if ruta == "":
            return

        imagen = cv2.imread(ruta)

        if imagen is None:
            messagebox.showerror(
                "Error",
                "No se pudo abrir la imagen seleccionada"
            )
            return

        detector = cv2.QRCodeDetector()
        texto, puntos, _ = detector.detectAndDecode(imagen)

        if texto:
            self.procesar_texto_qr(texto)
        else:
            messagebox.showwarning(
                "Aviso",
                "No se detectó ningún QR en la imagen"
            )

    def consultar_libro_actual(self):
        if self.id_libro_actual is None:
            messagebox.showwarning(
                "Aviso",
                "Primero escanea un QR de libro"
            )
            return

        respuesta = api_client.obtener_libro_por_id(self.id_libro_actual)

        if respuesta.get("success"):
            self.libro_actual = respuesta.get("libro")
            self.mostrar_libro_actual()
            messagebox.showinfo(
                "Información actualizada",
                "Datos del libro actualizados correctamente"
            )
        else:
            messagebox.showerror(
                "Error",
                respuesta.get("mensaje", "No se pudo consultar el libro")
            )

    def registrar_prestamo_qr(self):
        if self.id_libro_actual is None:
            messagebox.showwarning(
                "Aviso",
                "Primero escanea un QR de libro"
            )
            return

        if self.usuario["rol"] != "bibliotecario":
            messagebox.showerror(
                "Acceso denegado",
                "Solo el bibliotecario puede registrar préstamos"
            )
            return

        ventana = tk.Toplevel(self.ventana)
        ventana.title("Seleccionar usuario")
        ventana.geometry("450x180")
        ventana.resizable(False, False)
        ventana.grab_set()

        frame = tk.Frame(ventana, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Selecciona el usuario al que se prestará el libro:"
        ).pack(pady=5)

        usuarios_respuesta = api_client.obtener_usuarios()

        if not usuarios_respuesta.get("success"):
            messagebox.showerror(
                "Error",
                usuarios_respuesta.get("mensaje", "No se pudieron cargar los usuarios")
            )
            ventana.destroy()
            return

        usuarios = usuarios_respuesta.get("usuarios", [])

        usuario_combo = ttk.Combobox(frame, width=45, state="readonly")
        valores = []

        for usuario in usuarios:
            texto = f"{usuario['id_usuario']} - {usuario['nombre']} ({usuario['rol']})"
            valores.append(texto)

        usuario_combo["values"] = valores
        usuario_combo.pack(pady=10)

        if valores:
            usuario_combo.current(0)

        def confirmar_prestamo():
            texto_usuario = usuario_combo.get()

            if texto_usuario == "":
                messagebox.showwarning("Aviso", "Selecciona un usuario")
                return

            try:
                id_usuario = int(texto_usuario.split(" - ")[0])
            except ValueError:
                messagebox.showerror("Error", "No se pudo obtener el ID del usuario")
                return

            respuesta = api_client.registrar_prestamo(id_usuario, self.id_libro_actual)

            if respuesta.get("success"):
                messagebox.showinfo("Correcto", respuesta.get("mensaje"))
                ventana.destroy()
                self.consultar_libro_actual()
            else:
                messagebox.showerror("Error", respuesta.get("mensaje"))

        tk.Button(
            frame,
            text="Confirmar préstamo",
            width=20,
            command=confirmar_prestamo
        ).pack(pady=5)

    def registrar_devolucion_qr(self):
        if self.id_libro_actual is None:
            messagebox.showwarning(
                "Aviso",
                "Primero escanea un QR de libro"
            )
            return

        if self.usuario["rol"] != "bibliotecario":
            messagebox.showerror(
                "Acceso denegado",
                "Solo el bibliotecario puede registrar devoluciones"
            )
            return

        prestamos_respuesta = api_client.obtener_prestamos()

        if not prestamos_respuesta.get("success"):
            messagebox.showerror(
                "Error",
                prestamos_respuesta.get("mensaje", "No se pudieron obtener los préstamos")
            )
            return

        prestamos = prestamos_respuesta.get("prestamos", [])

        prestamo_encontrado = None

        for prestamo in prestamos:
            if str(prestamo["id_libro"]) == str(self.id_libro_actual):
                prestamo_encontrado = prestamo
                break

        if prestamo_encontrado is None:
            messagebox.showwarning(
                "Aviso",
                "No hay ningún préstamo activo para este libro"
            )
            return

        confirmar = messagebox.askyesno(
            "Confirmar devolución",
            f"¿Registrar devolución del libro '{prestamo_encontrado['titulo_libro']}'?"
        )

        if not confirmar:
            return

        respuesta = api_client.registrar_devolucion(prestamo_encontrado["id_prestamo"])

        if respuesta.get("success"):
            messagebox.showinfo("Correcto", respuesta.get("mensaje"))
            self.consultar_libro_actual()
        else:
            messagebox.showerror("Error", respuesta.get("mensaje"))