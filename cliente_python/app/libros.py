import tkinter as tk
from tkinter import ttk, messagebox
import api_client


class LibrosWindow:
    def __init__(self, root, usuario):
        self.root = root
        self.usuario = usuario
        self.libros = []

        self.ventana = tk.Toplevel(self.root)
        self.ventana.title("Catálogo de libros")
        self.ventana.geometry("900x520")
        self.ventana.resizable(False, False)

        self.crear_interfaz()
        self.cargar_libros()

    def crear_interfaz(self):
        frame = tk.Frame(self.ventana, padx=15, pady=15)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Catálogo de libros",
            font=("Arial", 16, "bold")
        ).pack(pady=5)

        buscador_frame = tk.Frame(frame)
        buscador_frame.pack(fill="x", pady=10)

        tk.Label(buscador_frame, text="Buscar:").pack(side="left")

        self.buscar_entry = tk.Entry(buscador_frame, width=40)
        self.buscar_entry.pack(side="left", padx=8)

        tk.Button(
            buscador_frame,
            text="Buscar",
            command=self.buscar_libros
        ).pack(side="left", padx=5)

        tk.Button(
            buscador_frame,
            text="Mostrar todos",
            command=self.mostrar_todos
        ).pack(side="left", padx=5)

        columnas = ("id", "titulo", "autor", "anio", "disponible")

        self.tabla = ttk.Treeview(
            frame,
            columns=columnas,
            show="headings",
            height=14
        )

        self.tabla.heading("id", text="ID")
        self.tabla.heading("titulo", text="Título")
        self.tabla.heading("autor", text="Autor")
        self.tabla.heading("anio", text="Año")
        self.tabla.heading("disponible", text="Disponible")

        self.tabla.column("id", width=50)
        self.tabla.column("titulo", width=280)
        self.tabla.column("autor", width=220)
        self.tabla.column("anio", width=80)
        self.tabla.column("disponible", width=100)

        self.tabla.pack(fill="both", expand=True, pady=10)

        botones_frame = tk.Frame(frame)
        botones_frame.pack(fill="x", pady=5)

        tk.Button(
            botones_frame,
            text="Actualizar",
            width=15,
            command=self.cargar_libros
        ).pack(side="left", padx=5)

        if self.usuario["rol"] == "bibliotecario":
            tk.Button(
                botones_frame,
                text="Añadir libro",
                width=15,
                command=self.abrir_formulario_anadir
            ).pack(side="left", padx=5)

            tk.Button(
                botones_frame,
                text="Editar libro",
                width=15,
                command=self.abrir_formulario_editar
            ).pack(side="left", padx=5)

            tk.Button(
                botones_frame,
                text="Eliminar libro",
                width=15,
                command=self.eliminar_libro
            ).pack(side="left", padx=5)

        tk.Button(
            botones_frame,
            text="Cerrar",
            width=15,
            command=self.ventana.destroy
        ).pack(side="right", padx=5)

    def cargar_libros(self):
        respuesta = api_client.obtener_libros()

        if not respuesta.get("success"):
            messagebox.showerror(
                "Error",
                respuesta.get("mensaje", "No se pudieron cargar los libros")
            )
            return

        self.libros = respuesta.get("libros", [])
        self.mostrar_libros(self.libros)

    def mostrar_libros(self, libros):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        for libro in libros:
            disponible = "Sí" if str(libro["disponible"]) == "1" else "No"

            self.tabla.insert(
                "",
                "end",
                values=(
                    libro["id_libro"],
                    libro["titulo"],
                    libro["autor"],
                    libro["anio"],
                    disponible
                )
            )

    def buscar_libros(self):
        texto = self.buscar_entry.get().strip().lower()

        if texto == "":
            self.mostrar_libros(self.libros)
            return

        resultados = []

        for libro in self.libros:
            titulo = libro["titulo"].lower()
            autor = libro["autor"].lower()

            if texto in titulo or texto in autor:
                resultados.append(libro)

        self.mostrar_libros(resultados)

    def mostrar_todos(self):
        self.buscar_entry.delete(0, tk.END)
        self.mostrar_libros(self.libros)

    def obtener_libro_seleccionado(self):
        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning("Aviso", "Selecciona un libro primero")
            return None

        valores = self.tabla.item(seleccion[0], "values")

        return {
            "id_libro": valores[0],
            "titulo": valores[1],
            "autor": valores[2],
            "anio": valores[3],
            "disponible": 1 if valores[4] == "Sí" else 0
        }

    def abrir_formulario_anadir(self):
        FormularioLibro(
            self.ventana,
            titulo_ventana="Añadir libro",
            callback_guardar=self.guardar_nuevo_libro
        )

    def abrir_formulario_editar(self):
        libro = self.obtener_libro_seleccionado()

        if libro is None:
            return

        FormularioLibro(
            self.ventana,
            titulo_ventana="Editar libro",
            callback_guardar=self.guardar_edicion_libro,
            libro=libro
        )

    def guardar_nuevo_libro(self, datos):
        respuesta = api_client.crear_libro(
            datos["titulo"],
            datos["autor"],
            datos["anio"],
            datos["disponible"]
        )

        if respuesta.get("success"):
            messagebox.showinfo("Correcto", respuesta.get("mensaje"))
            self.cargar_libros()
        else:
            messagebox.showerror("Error", respuesta.get("mensaje"))

    def guardar_edicion_libro(self, datos):
        respuesta = api_client.editar_libro(
            datos["id_libro"],
            datos["titulo"],
            datos["autor"],
            datos["anio"],
            datos["disponible"]
        )

        if respuesta.get("success"):
            messagebox.showinfo("Correcto", respuesta.get("mensaje"))
            self.cargar_libros()
        else:
            messagebox.showerror("Error", respuesta.get("mensaje"))

    def eliminar_libro(self):
        libro = self.obtener_libro_seleccionado()

        if libro is None:
            return

        confirmar = messagebox.askyesno(
            "Confirmar",
            f"¿Seguro que quieres eliminar el libro '{libro['titulo']}'?"
        )

        if not confirmar:
            return

        respuesta = api_client.eliminar_libro(libro["id_libro"])

        if respuesta.get("success"):
            messagebox.showinfo("Correcto", respuesta.get("mensaje"))
            self.cargar_libros()
        else:
            messagebox.showerror("Error", respuesta.get("mensaje"))


class FormularioLibro:
    def __init__(self, parent, titulo_ventana, callback_guardar, libro=None):
        self.parent = parent
        self.callback_guardar = callback_guardar
        self.libro = libro

        self.ventana = tk.Toplevel(self.parent)
        self.ventana.title(titulo_ventana)
        self.ventana.geometry("350x330")
        self.ventana.resizable(False, False)
        self.ventana.grab_set()

        self.crear_interfaz(titulo_ventana)

    def crear_interfaz(self, titulo_ventana):
        frame = tk.Frame(self.ventana, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text=titulo_ventana,
            font=("Arial", 14, "bold")
        ).pack(pady=10)

        tk.Label(frame, text="Título:").pack(anchor="w")
        self.titulo_entry = tk.Entry(frame, width=35)
        self.titulo_entry.pack(pady=5)

        tk.Label(frame, text="Autor:").pack(anchor="w")
        self.autor_entry = tk.Entry(frame, width=35)
        self.autor_entry.pack(pady=5)

        tk.Label(frame, text="Año:").pack(anchor="w")
        self.anio_entry = tk.Entry(frame, width=35)
        self.anio_entry.pack(pady=5)

        self.disponible_var = tk.IntVar(value=1)

        tk.Checkbutton(
            frame,
            text="Disponible",
            variable=self.disponible_var
        ).pack(anchor="w", pady=5)

        botones_frame = tk.Frame(frame)
        botones_frame.pack(pady=15)

        tk.Button(
            botones_frame,
            text="Guardar",
            width=12,
            command=self.guardar
        ).pack(side="left", padx=5)

        tk.Button(
            botones_frame,
            text="Cancelar",
            width=12,
            command=self.ventana.destroy
        ).pack(side="left", padx=5)

        if self.libro:
            self.cargar_datos_libro()

    def cargar_datos_libro(self):
        self.titulo_entry.insert(0, self.libro["titulo"])
        self.autor_entry.insert(0, self.libro["autor"])
        self.anio_entry.insert(0, self.libro["anio"])
        self.disponible_var.set(self.libro["disponible"])

    def guardar(self):
        titulo = self.titulo_entry.get().strip()
        autor = self.autor_entry.get().strip()
        anio = self.anio_entry.get().strip()
        disponible = self.disponible_var.get()

        if titulo == "" or autor == "" or anio == "":
            messagebox.showwarning("Aviso", "Todos los campos son obligatorios")
            return

        if not anio.isdigit():
            messagebox.showwarning("Aviso", "El año debe ser un número")
            return

        datos = {
            "titulo": titulo,
            "autor": autor,
            "anio": int(anio),
            "disponible": disponible
        }

        if self.libro:
            datos["id_libro"] = self.libro["id_libro"]

        self.callback_guardar(datos)
        self.ventana.destroy()