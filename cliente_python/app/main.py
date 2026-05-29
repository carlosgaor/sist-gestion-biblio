import tkinter as tk
from login import LoginWindow
from libros import LibrosWindow
from prestamos import PrestamosWindow
from usuarios import UsuariosWindow
from qr import QRWindow


class MainApp:
    def __init__(self, root):
        self.root = root
        self.usuario = None
        self.frame_principal = None

        LoginWindow(self.root, self.mostrar_panel_principal)

    def mostrar_panel_principal(self, usuario):
        self.usuario = usuario

        self.root.title("Biblioteca - Panel Principal")
        self.root.geometry("600x520")
        self.root.resizable(False, False)

        self.frame_principal = tk.Frame(self.root, padx=20, pady=20)
        self.frame_principal.pack(expand=True, fill="both")

        tk.Label(
            self.frame_principal,
            text="Panel principal",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        texto_usuario = f"Usuario: {usuario['nombre']} | Rol: {usuario['rol']}"
        tk.Label(
            self.frame_principal,
            text=texto_usuario,
            font=("Arial", 11)
        ).pack(pady=5)

        tk.Label(
            self.frame_principal,
            text="Cliente conectado correctamente con la API PHP",
            fg="green"
        ).pack(pady=15)

        tk.Button(
            self.frame_principal,
            text="Ver catálogo de libros",
            width=28,
            command=self.abrir_libros
        ).pack(pady=7)

        tk.Button(
            self.frame_principal,
            text="Gestión mediante QR",
            width=28,
            command=self.abrir_qr
        ).pack(pady=7)

        if usuario["rol"] == "bibliotecario":
            tk.Button(
                self.frame_principal,
                text="Gestión de préstamos",
                width=28,
                command=self.abrir_prestamos
            ).pack(pady=7)

            tk.Button(
                self.frame_principal,
                text="Gestión de usuarios",
                width=28,
                command=self.abrir_usuarios
            ).pack(pady=7)

        tk.Button(
            self.frame_principal,
            text="Salir",
            width=28,
            command=self.root.destroy
        ).pack(pady=7)

    def abrir_libros(self):
        LibrosWindow(self.root, self.usuario)

    def abrir_prestamos(self):
        PrestamosWindow(self.root, self.usuario)

    def abrir_usuarios(self):
        UsuariosWindow(self.root, self.usuario)

    def abrir_qr(self):
        QRWindow(self.root, self.usuario)


if __name__ == "__main__":
    root = tk.Tk()
    app = MainApp(root)
    root.mainloop()