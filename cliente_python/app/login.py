import tkinter as tk
from tkinter import messagebox
import api_client


class LoginWindow:
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success

        self.root.title("Login - Biblioteca")
        self.root.geometry("350x250")
        self.root.resizable(False, False)

        self.frame = tk.Frame(self.root, padx=20, pady=20)
        self.frame.pack(expand=True)

        tk.Label(
            self.frame,
            text="Sistema de Biblioteca",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        tk.Label(self.frame, text="Email:").pack(anchor="w")
        self.email_entry = tk.Entry(self.frame, width=35)
        self.email_entry.pack(pady=5)

        tk.Label(self.frame, text="Contraseña:").pack(anchor="w")
        self.password_entry = tk.Entry(self.frame, width=35, show="*")
        self.password_entry.pack(pady=5)

        tk.Button(
            self.frame,
            text="Iniciar sesión",
            width=20,
            command=self.iniciar_sesion
        ).pack(pady=15)

        self.email_entry.insert(0, "admin@biblioteca.com")
        self.password_entry.insert(0, "1234")

    def iniciar_sesion(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        if email == "" or password == "":
            messagebox.showwarning("Aviso", "Introduce email y contraseña")
            return

        respuesta = api_client.login(email, password)

        if respuesta.get("success"):
            usuario = respuesta.get("usuario")
            messagebox.showinfo("Correcto", "Login correcto")
            self.frame.destroy()
            self.on_login_success(usuario)
        else:
            messagebox.showerror(
                "Error",
                respuesta.get("mensaje", "Error al iniciar sesión")
            )