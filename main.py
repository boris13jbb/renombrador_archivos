"""
Renombrador de Archivos — aplicación de escritorio para Windows.
Permite renombrar uno o varios archivos conservando la extensión original.
"""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# Caracteres no permitidos en nombres de archivo en Windows
CARACTERES_INVALIDOS = r'<>:"/\\|?*'
NOMBRES_RESERVADOS_WINDOWS = {
    "CON", "PRN", "AUX", "NUL",
    "COM1", "COM2", "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "COM9",
    "LPT1", "LPT2", "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9",
}

# Tipos de serie disponibles al renombrar varios archivos
TIPO_SERIE_NUMERICA = "numerica"
TIPO_SERIE_ALFABETICA = "alfabetica"
TIPO_SERIE_ROMANA = "romana"

TIPOS_SERIE = {
    TIPO_SERIE_NUMERICA: "Numérica (001, 002, 003…)",
    TIPO_SERIE_ALFABETICA: "Alfabética (a, b, c…)",
    TIPO_SERIE_ROMANA: "Romana (i, ii, iii…)",
}


def generar_sufijo_serie(tipo_serie: str, indice: int) -> str:
    """
    Genera el sufijo de serie según el tipo elegido.
    El índice comienza en 1.
    """
    if tipo_serie == TIPO_SERIE_ALFABETICA:
        return _sufijo_alfabetico(indice)
    if tipo_serie == TIPO_SERIE_ROMANA:
        return _sufijo_romano(indice)
    return f"{indice:03d}"


def _sufijo_alfabetico(indice: int) -> str:
    """Convierte 1→a, 2→b, …, 26→z, 27→aa (estilo columnas Excel)."""
    if indice < 1:
        return "a"
    letras: list[str] = []
    numero = indice
    while numero > 0:
        numero, resto = divmod(numero - 1, 26)
        letras.append(chr(ord("a") + resto))
    return "".join(reversed(letras))


def _sufijo_romano(indice: int) -> str:
    """Convierte un número entero positivo a numeración romana en minúsculas."""
    if indice < 1:
        return "i"
    pares = [
        (1000, "m"), (900, "cm"), (500, "d"), (400, "cd"),
        (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
        (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i"),
    ]
    restante = indice
    resultado: list[str] = []
    for valor, simbolo in pares:
        while restante >= valor:
            resultado.append(simbolo)
            restante -= valor
    return "".join(resultado)


def validar_nombre(nombre: str, permitir_vacio: bool = False) -> tuple[bool, str]:
    """
    Valida que el nombre sea apto para Windows.
    Devuelve (es_valido, mensaje_error).
    """
    if not nombre or not nombre.strip():
        if permitir_vacio:
            return True, ""
        return False, "Escribe un nombre válido."

    nombre_limpio = nombre.strip()

    if any(c in nombre_limpio for c in CARACTERES_INVALIDOS):
        return False, (
            "El nombre contiene caracteres no permitidos.\n"
            f"No uses: {CARACTERES_INVALIDOS}"
        )

    if nombre_limpio.endswith(".") or nombre_limpio.endswith(" "):
        return False, "El nombre no puede terminar en punto o espacio."

    nombre_base = nombre_limpio.split(".")[0].upper()
    if nombre_base in NOMBRES_RESERVADOS_WINDOWS:
        return False, f'"{nombre_limpio}" es un nombre reservado en Windows.'

    return True, ""


def obtener_nombre_seguro(nombre_usuario: str, extensiones: list[str] | None = None) -> str:
    """
    Limpia el nombre escrito por el usuario.
    Si escribió la extensión por accidente y coincide con la del archivo, la quita.
    """
    nombre = nombre_usuario.strip()
    if not nombre or not extensiones:
        return nombre

    extensiones_unicas = {ext.lower() for ext in extensiones if ext}
    if len(extensiones_unicas) != 1:
        return nombre

    extension = next(iter(extensiones_unicas))
    if nombre.lower().endswith(extension):
        sin_extension = nombre[: -len(extension)].strip()
        if sin_extension:
            return sin_extension

    return nombre


class RenombradorApp:
    """Interfaz gráfica principal del renombrador de archivos."""

    def __init__(self, ventana: tk.Tk) -> None:
        self.ventana = ventana
        self.ventana.title("Renombrador de Archivos")
        self.ventana.geometry("720x680")
        self.ventana.minsize(600, 560)

        self.archivos_seleccionados: list[str] = []
        self.vista_previa_datos: list[tuple[str, str, str]] = []
        self.vista_previa_generada = False

        self._crear_interfaz()

    def _crear_interfaz(self) -> None:
        """Construye todos los elementos de la ventana."""
        contenedor = ttk.Frame(self.ventana, padding=16)
        contenedor.pack(fill=tk.BOTH, expand=True)

        titulo = ttk.Label(
            contenedor,
            text="Renombrador de Archivos",
            font=("Segoe UI", 16, "bold"),
        )
        titulo.pack(anchor=tk.W, pady=(0, 4))

        subtitulo = ttk.Label(
            contenedor,
            text="Selecciona archivos, escribe el nuevo nombre y revisa la vista previa antes de confirmar.",
            wraplength=680,
        )
        subtitulo.pack(anchor=tk.W, pady=(0, 12))

        marco_botones = ttk.Frame(contenedor)
        marco_botones.pack(fill=tk.X, pady=(0, 8))

        ttk.Button(
            marco_botones,
            text="Seleccionar archivos",
            command=self.seleccionar_archivos,
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(
            marco_botones,
            text="Limpiar lista",
            command=self.limpiar_lista,
        ).pack(side=tk.LEFT)

        marco_lista = ttk.LabelFrame(contenedor, text="Archivos seleccionados", padding=8)
        marco_lista.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        self.lista_archivos = tk.Listbox(
            marco_lista,
            height=8,
            selectmode=tk.EXTENDED,
            font=("Consolas", 10),
        )
        scroll_lista = ttk.Scrollbar(
            marco_lista, orient=tk.VERTICAL, command=self.lista_archivos.yview
        )
        self.lista_archivos.configure(yscrollcommand=scroll_lista.set)
        self.lista_archivos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_lista.pack(side=tk.RIGHT, fill=tk.Y)

        marco_nombre = ttk.LabelFrame(contenedor, text="Nuevo nombre", padding=8)
        marco_nombre.pack(fill=tk.X, pady=(0, 8))

        self.etiqueta_nombre = ttk.Label(
            marco_nombre,
            text="Escribe el nombre sin extensión (se conservará automáticamente):",
        )
        self.etiqueta_nombre.pack(anchor=tk.W)

        self.campo_nombre = ttk.Entry(marco_nombre, font=("Segoe UI", 11))
        self.campo_nombre.pack(fill=tk.X, pady=(4, 8))
        self.campo_nombre.bind("<KeyRelease>", self._al_cambiar_entrada)

        self.var_sin_extension = tk.BooleanVar(value=False)
        self.check_sin_extension = ttk.Checkbutton(
            marco_nombre,
            text="Sin extensión (el archivo quedará sin .pdf, .jpg, etc.)",
            variable=self.var_sin_extension,
            command=self._al_cambiar_opciones_nombre,
        )
        self.check_sin_extension.pack(anchor=tk.W, pady=(0, 4))

        self.var_serie = tk.BooleanVar(value=False)
        self.check_serie = ttk.Checkbutton(
            marco_nombre,
            text="Renombrar en serie (varios archivos con sufijo automático)",
            variable=self.var_serie,
            command=self._al_toggle_serie,
        )
        self.check_serie.pack(anchor=tk.W, pady=(0, 4))

        self.marco_tipo_serie = ttk.Frame(marco_nombre)
        self.marco_tipo_serie.pack(anchor=tk.W, fill=tk.X, pady=(0, 4))

        ttk.Label(self.marco_tipo_serie, text="Tipo de serie:").pack(side=tk.LEFT, padx=(16, 8))

        self.var_tipo_serie = tk.StringVar(value=TIPO_SERIE_NUMERICA)
        for clave, etiqueta in TIPOS_SERIE.items():
            ttk.Radiobutton(
                self.marco_tipo_serie,
                text=etiqueta,
                value=clave,
                variable=self.var_tipo_serie,
                command=self._al_cambiar_entrada,
            ).pack(side=tk.LEFT, padx=(0, 12))

        self.var_sin_nombre_base = tk.BooleanVar(value=False)
        self.check_sin_nombre_base = ttk.Checkbutton(
            marco_nombre,
            text="Sin nombre base (solo el sufijo de la serie: 001, a, i…)",
            variable=self.var_sin_nombre_base,
            command=self._al_cambiar_entrada,
        )
        self.check_sin_nombre_base.pack(anchor=tk.W, pady=(4, 0))

        self._actualizar_opciones_serie()

        marco_previa = ttk.LabelFrame(contenedor, text="Vista previa", padding=8)
        marco_previa.pack(fill=tk.BOTH, expand=True, pady=(0, 12))

        self.texto_previa = tk.Text(
            marco_previa,
            height=8,
            font=("Consolas", 10),
            state=tk.DISABLED,
            wrap=tk.WORD,
        )
        scroll_previa = ttk.Scrollbar(
            marco_previa, orient=tk.VERTICAL, command=self.texto_previa.yview
        )
        self.texto_previa.configure(yscrollcommand=scroll_previa.set)
        self.texto_previa.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_previa.pack(side=tk.RIGHT, fill=tk.Y)

        marco_acciones = ttk.Frame(contenedor)
        marco_acciones.pack(fill=tk.X)

        ttk.Button(
            marco_acciones,
            text="Vista previa",
            command=self.generar_vista_previa,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.btn_renombrar = ttk.Button(
            marco_acciones,
            text="Renombrar",
            command=self.renombrar_archivos,
            state=tk.DISABLED,
        )
        self.btn_renombrar.pack(side=tk.LEFT)

        self.etiqueta_estado = ttk.Label(contenedor, text="", foreground="#555555")
        self.etiqueta_estado.pack(anchor=tk.W, pady=(8, 0))

    def _al_cambiar_entrada(self, _evento=None) -> None:
        """Invalida la vista previa cuando cambian los datos de entrada."""
        self.vista_previa_generada = False
        self.vista_previa_datos = []
        self.btn_renombrar.config(state=tk.DISABLED)
        self.etiqueta_estado.config(text="")

    def _al_cambiar_opciones_nombre(self) -> None:
        """Actualiza textos de ayuda según las opciones de nombre activas."""
        self._actualizar_etiqueta_nombre()
        self._al_cambiar_entrada()

    def _actualizar_etiqueta_nombre(self) -> None:
        """Adapta la etiqueta del campo de nombre según las opciones elegidas."""
        if self.var_sin_nombre_base.get() and self.var_serie.get():
            texto = "Nombre base opcional (puedes dejarlo vacío si usas solo el sufijo):"
        elif self.var_sin_extension.get():
            texto = "Escribe el nuevo nombre (el archivo quedará sin extensión):"
        else:
            texto = "Escribe el nombre sin extensión (se conservará automáticamente):"
        self.etiqueta_nombre.config(text=texto)

    def _al_toggle_serie(self) -> None:
        """Activa o desactiva las opciones de tipo de serie."""
        self._actualizar_opciones_serie()
        self._actualizar_etiqueta_nombre()
        self._al_cambiar_entrada()

    def _actualizar_opciones_serie(self) -> None:
        """Habilita las opciones de serie solo cuando el modo serie está activo."""
        en_serie = self.var_serie.get()
        estado = tk.NORMAL if en_serie else tk.DISABLED
        for hijo in self.marco_tipo_serie.winfo_children():
            try:
                hijo.configure(state=estado)
            except tk.TclError:
                pass
        if hasattr(self, "check_sin_nombre_base"):
            try:
                self.check_sin_nombre_base.configure(state=estado)
            except tk.TclError:
                pass
        if not en_serie:
            self.var_sin_nombre_base.set(False)

    def _extensiones_seleccionadas(self) -> list[str]:
        """Obtiene las extensiones de los archivos en la lista."""
        return [os.path.splitext(os.path.basename(ruta))[1] for ruta in self.archivos_seleccionados]

    def _mostrar_en_lista(self) -> None:
        """Actualiza el Listbox con los archivos seleccionados."""
        self.lista_archivos.delete(0, tk.END)
        for ruta in self.archivos_seleccionados:
            self.lista_archivos.insert(tk.END, ruta)

    def _mostrar_en_previa(self, lineas: list[str]) -> None:
        """Escribe contenido en el área de vista previa."""
        self.texto_previa.config(state=tk.NORMAL)
        self.texto_previa.delete("1.0", tk.END)
        if lineas:
            self.texto_previa.insert(tk.END, "\n".join(lineas))
        else:
            self.texto_previa.insert(
                tk.END,
                "Pulsa «Vista previa» para ver los cambios antes de renombrar.",
            )
        self.texto_previa.config(state=tk.DISABLED)

    def mostrar_error(self, mensaje: str) -> None:
        """Muestra un mensaje de error al usuario."""
        messagebox.showerror("Error", mensaje, parent=self.ventana)

    def mostrar_exito(self, mensaje: str) -> None:
        """Muestra un mensaje de éxito al usuario."""
        messagebox.showinfo("Éxito", mensaje, parent=self.ventana)

    def seleccionar_archivos(self) -> None:
        """Abre el diálogo para elegir uno o varios archivos."""
        rutas = filedialog.askopenfilenames(
            title="Seleccionar archivos para renombrar",
            filetypes=[("Todos los archivos", "*.*")],
        )
        if not rutas:
            return

        for ruta in rutas:
            if ruta not in self.archivos_seleccionados:
                self.archivos_seleccionados.append(ruta)

        self._mostrar_en_lista()
        self._al_cambiar_entrada()
        self.etiqueta_estado.config(
            text=f"{len(self.archivos_seleccionados)} archivo(s) en la lista."
        )

    def limpiar_lista(self) -> None:
        """Vacía la selección, el nombre y la vista previa."""
        self.archivos_seleccionados.clear()
        self.lista_archivos.delete(0, tk.END)
        self.campo_nombre.delete(0, tk.END)
        self.var_serie.set(False)
        self.var_tipo_serie.set(TIPO_SERIE_NUMERICA)
        self.var_sin_extension.set(False)
        self.var_sin_nombre_base.set(False)
        self._actualizar_opciones_serie()
        self._actualizar_etiqueta_nombre()
        self.vista_previa_datos = []
        self.vista_previa_generada = False
        self.btn_renombrar.config(state=tk.DISABLED)
        self._mostrar_en_previa([])
        self.etiqueta_estado.config(text="Lista limpiada.")

    def _calcular_nuevos_nombres(self) -> tuple[list[tuple[str, str, str]] | None, str]:
        """
        Calcula la lista de (ruta_origen, nombre_actual, ruta_destino).
        Devuelve (None, mensaje_error) si hay un problema de validación.
        """
        if not self.archivos_seleccionados:
            return None, "Selecciona al menos un archivo."

        extensiones = self._extensiones_seleccionadas()
        en_serie = self.var_serie.get()
        sin_extension = self.var_sin_extension.get()
        sin_nombre_base = self.var_sin_nombre_base.get() and en_serie

        if sin_nombre_base and not en_serie:
            return None, (
                "La opción «Sin nombre base» solo está disponible "
                "con «Renombrar en serie» activado."
            )

        nombre_usuario = obtener_nombre_seguro(self.campo_nombre.get(), extensiones)
        es_valido, mensaje = validar_nombre(nombre_usuario, permitir_vacio=sin_nombre_base)
        if not es_valido:
            return None, mensaje

        cantidad = len(self.archivos_seleccionados)

        if cantidad > 1 and not en_serie:
            return None, (
                "Seleccionaste varios archivos.\n"
                "Activa «Renombrar en serie» o deja solo un archivo en la lista."
            )

        resultados: list[tuple[str, str, str]] = []
        destinos_vistos: set[str] = set()

        for indice, ruta_origen in enumerate(self.archivos_seleccionados, start=1):
            if not os.path.isfile(ruta_origen):
                nombre_actual = os.path.basename(ruta_origen)
                return None, f"El archivo ya no existe:\n{nombre_actual}"

            directorio = os.path.dirname(ruta_origen)
            nombre_actual = os.path.basename(ruta_origen)
            _, extension = os.path.splitext(nombre_actual)
            extension_final = "" if sin_extension else extension

            if en_serie:
                sufijo = generar_sufijo_serie(self.var_tipo_serie.get(), indice)
                if sin_nombre_base:
                    nombre_nuevo = f"{sufijo}{extension_final}"
                else:
                    nombre_nuevo = f"{nombre_usuario}_{sufijo}{extension_final}"
            else:
                nombre_nuevo = f"{nombre_usuario}{extension_final}"

            if not nombre_nuevo:
                return None, "Escribe un nombre válido."

            ruta_destino = os.path.join(directorio, nombre_nuevo)
            clave_destino = os.path.normcase(ruta_destino)

            if clave_destino in destinos_vistos:
                return None, (
                    f"Dos archivos quedarían con el mismo nombre:\n{nombre_nuevo}"
                )
            destinos_vistos.add(clave_destino)

            resultados.append((ruta_origen, nombre_actual, ruta_destino))

        return resultados, ""

    def _destino_ocupado(self, ruta_origen: str, ruta_destino: str) -> bool:
        """Indica si la ruta destino ya existe y pertenece a otro archivo."""
        if not os.path.exists(ruta_destino):
            return False
        return os.path.normcase(ruta_origen) != os.path.normcase(ruta_destino)

    def generar_vista_previa(self) -> None:
        """Genera y muestra la vista previa de los cambios."""
        datos, error = self._calcular_nuevos_nombres()
        if error:
            self.mostrar_error(error)
            self.vista_previa_generada = False
            self.btn_renombrar.config(state=tk.DISABLED)
            return

        lineas: list[str] = []
        hay_conflicto = False

        if self.var_sin_extension.get():
            lineas.append(
                "⚠ Modo sin extensión: Windows puede no reconocer el tipo de archivo."
            )
            lineas.append("")

        for ruta_origen, nombre_actual, ruta_destino in datos:
            nombre_nuevo = os.path.basename(ruta_destino)
            lineas.append(f"{nombre_actual} → {nombre_nuevo}")
            lineas.append(f"   Ruta: {ruta_destino}")

            if os.path.normcase(ruta_origen) == os.path.normcase(ruta_destino):
                lineas.append("   (sin cambios)")
            elif self._destino_ocupado(ruta_origen, ruta_destino):
                hay_conflicto = True
                lineas.append("   ⚠ Ya existe un archivo con ese nombre.")

        if hay_conflicto:
            lineas.append("")
            lineas.append(
                "Ya existe un archivo con ese nombre. "
                "Se pedirá confirmación antes de sobrescribir."
            )

        self.vista_previa_datos = datos
        self.vista_previa_generada = True
        self.btn_renombrar.config(state=tk.NORMAL)
        self._mostrar_en_previa(lineas)
        self.etiqueta_estado.config(text="La vista previa fue generada correctamente.")
        self.mostrar_exito("La vista previa fue generada correctamente.")

    def _confirmar_sobrescritura(self, archivos_existentes: list[str]) -> bool:
        """Pide confirmación explícita si algún destino ya existe."""
        if not archivos_existentes:
            return True

        lista = "\n".join(f"• {nombre}" for nombre in archivos_existentes)
        return messagebox.askyesno(
            "Confirmar sobrescritura",
            "Ya existe un archivo con ese nombre.\n\n"
            f"{lista}\n\n"
            "¿Deseas sobrescribir estos archivos?",
            parent=self.ventana,
            icon=messagebox.WARNING,
        )

    def _confirmar_renombrado(self, cantidad: int) -> bool:
        """Pide confirmación final antes de aplicar los cambios."""
        if cantidad == 1:
            texto = "¿Confirmas que deseas renombrar 1 archivo?"
        else:
            texto = f"¿Confirmas que deseas renombrar {cantidad} archivos?"

        return messagebox.askyesno(
            "Confirmar renombrado",
            texto + "\n\nEsta acción modificará los nombres en tu disco.",
            parent=self.ventana,
        )

    def _aplicar_renombrado(self, ruta_origen: str, ruta_destino: str) -> None:
        """
        Renombra un archivo en Windows.
        Si el destino existe (confirmado por el usuario), lo reemplaza.
        """
        if self._destino_ocupado(ruta_origen, ruta_destino):
            os.remove(ruta_destino)
        os.rename(ruta_origen, ruta_destino)

    def renombrar_archivos(self) -> None:
        """Ejecuta el renombrado tras validar vista previa y confirmaciones."""
        if not self.vista_previa_generada or not self.vista_previa_datos:
            self.mostrar_error(
                "Debes generar la vista previa antes de renombrar.\n"
                "Pulsa el botón «Vista previa»."
            )
            return

        datos_actuales, error = self._calcular_nuevos_nombres()
        if error:
            self.mostrar_error(error)
            return

        cambios = [
            (origen, destino)
            for origen, _, destino in datos_actuales
            if os.path.normcase(origen) != os.path.normcase(destino)
        ]

        if not cambios:
            self.mostrar_exito("No hay cambios que aplicar: los nombres ya coinciden.")
            return

        existentes = [
            os.path.basename(destino)
            for origen, destino in cambios
            if self._destino_ocupado(origen, destino)
        ]
        if existentes and not self._confirmar_sobrescritura(existentes):
            self.etiqueta_estado.config(text="Renombrado cancelado por el usuario.")
            return

        if not self._confirmar_renombrado(len(cambios)):
            self.etiqueta_estado.config(text="Renombrado cancelado por el usuario.")
            return

        renombrados = 0
        errores: list[str] = []

        for ruta_origen, ruta_destino in cambios:
            try:
                self._aplicar_renombrado(ruta_origen, ruta_destino)
                renombrados += 1
            except OSError:
                nombre = os.path.basename(ruta_origen)
                errores.append(nombre)

        mapa_origen_destino = {origen: destino for origen, destino in cambios}
        self.archivos_seleccionados = [
            mapa_origen_destino.get(r, r) for r in self.archivos_seleccionados
        ]
        self._mostrar_en_lista()
        self._al_cambiar_entrada()
        self._mostrar_en_previa([])

        if errores:
            detalle = ", ".join(errores[:5])
            self.mostrar_error(
                f"Ocurrió un error al renombrar el archivo.\n\nArchivos afectados: {detalle}"
            )
            self.etiqueta_estado.config(
                text=f"Se renombraron {renombrados} archivo(s); hubo errores."
            )
        else:
            self.mostrar_exito("Archivos renombrados correctamente.")
            self.etiqueta_estado.config(text="Archivos renombrados correctamente.")


def main() -> None:
    """Punto de entrada de la aplicación."""
    ventana = tk.Tk()
    estilo = ttk.Style()
    if "vista" in estilo.theme_names():
        estilo.theme_use("vista")
    RenombradorApp(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()
