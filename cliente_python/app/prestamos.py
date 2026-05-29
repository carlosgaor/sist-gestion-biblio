import tkinter as tk
from tkinter import ttk, messagebox
import api_client


class PrestamosWindow:
    def __init__(self, root, usuario):
        self.root = root
        self.usuario = usuario
        self.prestamos = []
        self.usuarios = []
        self.libros = []

        self.ventana = tk.Toplevel(self.root)
        self.ventana.title("Gestión de préstamos")
        self.ventana.geometry("950x550")
        self.ventana.resizable(False, False)

        self.crear_interfaz()
        self.cargar_datos()

    def crear_interfaz(self):
        frame = tk.Frame(self.ventana, padx=15, pady=15)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Gestión de préstamos",
            font=("Arial", 16, "bold")
        ).pack(pady=5)

        formulario_frame = tk.LabelFrame(
            frame,
            text="Registrar nuevo préstamo",
            padx=10,
            pady=10
        )
        formulario_frame.pack(fill="x", pady=10)

        tk.Label(formulario_frame, text="Usuario:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.usuario_combo = ttk.Combobox(formulario_frame, width=35, state="readonly")
        self.usuario_combo.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(formulario_frame, text="Libro disponible:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.libro_combo = ttk.Combobox(formulario_frame, width=40, state="readonly")
        self.libro_combo.grid(row=0, column=3, padx=5, pady=5)

        tk.Button(
            formulario_frame,
            text="Registrar préstamo",
            width=18,
            command=self.registrar_prestamo
        ).grid(row=0, column=4, padx=10, pady=5)

        tabla_frame = tk.LabelFrame(
            frame,
            text="Préstamos activos",
            padx=10,
            pady=10
        )
        tabla_frame.pack(fill="both", expand=True, pady=10)

        columnas = (
            "id_prestamo",
            "usuario",
            "email",
            "libro",
            "autor",
            "fecha"
        )

        self.tabla = ttk.Treeview(
            tabla_frame,
            columns=columnas,
            show="headings",
            height=13
        )

        self.tabla.heading("id_prestamo", text="ID préstamo")
        self.tabla.heading("usuario", text="Usuario")
        self.tabla.heading("email", text="Email")
        self.tabla.heading("libro", text="Libro")
        self.tabla.heading("autor", text="Autor")
        self.tabla.heading("fecha", text="Fecha préstamo")

        self.tabla.column("id_prestamo", width=90)
        self.tabla.column("usuario", width=150)
        self.tabla.column("email", width=190)
        self.tabla.column("libro", width=220)
        self.tabla.column("autor", width=170)
        self.tabla.column("fecha", width=120)

        self.tabla.pack(fill="both", expand=True)

        botones_frame = tk.Frame(frame)
        botones_frame.pack(fill="x", pady=8)

        tk.Button(
            botones_frame,
            text="Actualizar",
            width=18,
            command=self.cargar_datos
        ).pack(side="left", padx=5)

        tk.Button(
            botones_frame,
            text="Registrar devolución",
            width=18,
            command=self.registrar_devolucion
        ).pack(side="left", padx=5)

        tk.Button(
            botones_frame,
            text="Cerrar",
            width=18,
            command=self.ventana.destroy
        ).pack(side="right", padx=5)

    def cargar_datos(self):
        self.cargar_usuarios()
        self.cargar_libros()
        self.cargar_prestamos()

    def cargar_usuarios(self):
        respuesta = api_client.obtener_usuarios()

        if not respuesta.get("success"):
            messagebox.showerror(
                "Error",
                respuesta.get("mensaje", "No se pudieron cargar los usuarios")
            )
            return

        self.usuarios = respuesta.get("usuarios", [])

        valores = []
        for usuario in self.usuarios:
            texto = f"{usuario['id_usuario']} - {usuario['nombre']} ({usuario['rol']})"
            valores.append(texto)

        self.usuario_combo["values"] = valores

        if valores:
            self.usuario_combo.current(0)

    def cargar_libros(self):
        respuesta = api_client.obtener_libros()

        if not respuesta.get("success"):
            messagebox.showerror(
                "Error",
                respuesta.get("mensaje", "No se pudieron cargar los libros")
            )
            return

        todos_los_libros = respuesta.get("libros", [])

        self.libros = []
        valores = []

        for libro in todos_los_libros:
            if str(libro["disponible"]) == "1":
                self.libros.append(libro)
                texto = f"{libro['id_libro']} - {libro['titulo']} ({libro['autor']})"
                valores.append(texto)

        self.libro_combo["values"] = valores

        if valores:
            self.libro_combo.current(0)
        else:
            self.libro_combo.set("")

    def cargar_prestamos(self):
        respuesta = api_client.obtener_prestamos()

        if not respuesta.get("success"):
            messagebox.showerror(
                "Error",
                respuesta.get("mensaje", "No se pudieron cargar los préstamos")
            )
            return

        self.prestamos = respuesta.get("prestamos", [])
        self.mostrar_prestamos()

    def mostrar_prestamos(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        for prestamo in self.prestamos:
            self.tabla.insert(
                "",
                "end",
                values=(
                    prestamo["id_prestamo"],
                    prestamo["nombre_usuario"],
                    prestamo["email"],
                    prestamo["titulo_libro"],
                    prestamo["autor"],
                    prestamo["fecha_prestamo"]
                )
            )

    def obtener_id_desde_combo(self, texto):
        if texto == "":
            return None

        partes = texto.split(" - ")

        if len(partes) == 0:
            return None

        try:
            return int(partes[0])
        except ValueError:
            return None

    def registrar_prestamo(self):
        usuario_texto = self.usuario_combo.get()
        libro_texto = self.libro_combo.get()

        id_usuario = self.obtener_id_desde_combo(usuario_texto)
        id_libro = self.obtener_id_desde_combo(libro_texto)

        if id_usuario is None:
            messagebox.showwarning("Aviso", "Selecciona un usuario")
            return

        if id_libro is None:
            messagebox.showwarning("Aviso", "Selecciona un libro disponible")
            return

        respuesta = api_client.registrar_prestamo(id_usuario, id_libro)

        if respuesta.get("success"):
            messagebox.showinfo("Correcto", respuesta.get("mensaje"))
            self.cargar_datos()
        else:
            messagebox.showerror("Error", respuesta.get("mensaje"))

    def obtener_prestamo_seleccionado(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona un préstamo primero")
            return None

        valores = self.tabla.item(seleccion[0], "values")

        return {
            "id_prestamo": valores[0],
            "usuario": valores[1],
            "libro": valores[3]
        }

    def registrar_devolucion(self):
        prestamo = self.obtener_prestamo_seleccionado()

        if prestamo is None:
            return

        confirmar = messagebox.askyesno(
            "Confirmar devolución",
            f"¿Registrar devolución del libro '{prestamo['libro']}'?"
        )

        if not confirmar:
            return

        respuesta = api_client.registrar_devolucion(prestamo["id_prestamo"])

        if respuesta.get("success"):
            messagebox.showinfo("Correcto", respuesta.get("mensaje"))
            self.cargar_datos()
        else:
            messagebox.showerror("Error", respuesta.get("mensaje"))