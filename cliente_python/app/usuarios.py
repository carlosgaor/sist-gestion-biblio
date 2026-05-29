import tkinter as tk
from tkinter import ttk, messagebox
import api_client


class UsuariosWindow:
    def __init__(self, root, usuario):
        self.root = root
        self.usuario = usuario
        self.usuarios = []

        self.ventana = tk.Toplevel(self.root)
        self.ventana.title("Gestión de usuarios")
        self.ventana.geometry("800x500")
        self.ventana.resizable(False, False)

        self.crear_interfaz()
        self.cargar_usuarios()

    def crear_interfaz(self):
        frame = tk.Frame(self.ventana, padx=15, pady=15)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Gestión de usuarios",
            font=("Arial", 16, "bold")
        ).pack(pady=5)

        formulario_frame = tk.LabelFrame(
            frame,
            text="Crear nuevo usuario",
            padx=10,
            pady=10
        )
        formulario_frame.pack(fill="x", pady=10)

        tk.Label(formulario_frame, text="Nombre:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.nombre_entry = tk.Entry(formulario_frame, width=25)
        self.nombre_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(formulario_frame, text="Email:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.email_entry = tk.Entry(formulario_frame, width=25)
        self.email_entry.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(formulario_frame, text="Contraseña:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.password_entry = tk.Entry(formulario_frame, width=25, show="*")
        self.password_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(formulario_frame, text="Rol:").grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.rol_combo = ttk.Combobox(
            formulario_frame,
            values=["usuario", "bibliotecario"],
            width=22,
            state="readonly"
        )
        self.rol_combo.grid(row=1, column=3, padx=5, pady=5)
        self.rol_combo.current(0)

        tk.Button(
            formulario_frame,
            text="Crear usuario",
            width=18,
            command=self.crear_usuario
        ).grid(row=2, column=0, columnspan=4, pady=10)

        tabla_frame = tk.LabelFrame(
            frame,
            text="Usuarios registrados",
            padx=10,
            pady=10
        )
        tabla_frame.pack(fill="both", expand=True, pady=10)

        columnas = ("id", "nombre", "email", "rol")

        self.tabla = ttk.Treeview(
            tabla_frame,
            columns=columnas,
            show="headings",
            height=12
        )

        self.tabla.heading("id", text="ID")
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("email", text="Email")
        self.tabla.heading("rol", text="Rol")

        self.tabla.column("id", width=60)
        self.tabla.column("nombre", width=220)
        self.tabla.column("email", width=280)
        self.tabla.column("rol", width=130)

        self.tabla.pack(fill="both", expand=True)

        botones_frame = tk.Frame(frame)
        botones_frame.pack(fill="x", pady=8)

        tk.Button(
            botones_frame,
            text="Actualizar",
            width=18,
            command=self.cargar_usuarios
        ).pack(side="left", padx=5)

        tk.Button(
            botones_frame,
            text="Cerrar",
            width=18,
            command=self.ventana.destroy
        ).pack(side="right", padx=5)

    def cargar_usuarios(self):
        respuesta = api_client.obtener_usuarios()

        if not respuesta.get("success"):
            messagebox.showerror(
                "Error",
                respuesta.get("mensaje", "No se pudieron cargar los usuarios")
            )
            return

        self.usuarios = respuesta.get("usuarios", [])
        self.mostrar_usuarios()

    def mostrar_usuarios(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        for usuario in self.usuarios:
            self.tabla.insert(
                "",
                "end",
                values=(
                    usuario["id_usuario"],
                    usuario["nombre"],
                    usuario["email"],
                    usuario["rol"]
                )
            )

    def crear_usuario(self):
        nombre = self.nombre_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        rol = self.rol_combo.get()

        if nombre == "" or email == "" or password == "":
            messagebox.showwarning(
                "Aviso",
                "Nombre, email y contraseña son obligatorios"
            )
            return

        if "@" not in email:
            messagebox.showwarning(
                "Aviso",
                "Introduce un email válido"
            )
            return

        respuesta = api_client.crear_usuario(nombre, email, password, rol)

        if respuesta.get("success"):
            messagebox.showinfo("Correcto", respuesta.get("mensaje"))

            self.nombre_entry.delete(0, tk.END)
            self.email_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
            self.rol_combo.current(0)

            self.cargar_usuarios()
        else:
            messagebox.showerror("Error", respuesta.get("mensaje"))