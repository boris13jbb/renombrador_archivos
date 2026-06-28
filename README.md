# Renombrador de Archivos

Aplicación de escritorio sencilla para **Windows** que permite renombrar uno o varios archivos conservando la extensión original. La interfaz está en español y está pensada para usuarios sin conocimientos técnicos.

## ¿Qué hace esta aplicación?

- Permite **seleccionar uno o varios archivos** desde tu computadora.
- Te deja escribir un **nuevo nombre** sin preocuparte por la extensión (`.pdf`, `.jpg`, etc.) — o quitarla si lo necesitas.
- Puede renombrar **varios archivos en serie** con distintos tipos de sufijo:
  - **Numérica:** `vacaciones_001.jpg`, `vacaciones_002.jpg`
  - **Alfabética:** `vacaciones_a.jpg`, `vacaciones_b.jpg`
  - **Romana:** `vacaciones_i.jpg`, `vacaciones_ii.jpg`
- Muestra una **vista previa** antes de aplicar cualquier cambio.
- Pide **confirmación** antes de renombrar.
- **No sobrescribe** archivos existentes sin avisarte primero.

## Requisitos

- **Windows 10 o superior**
- **Python 3.8 o superior** (recomendado Python 3.10+)
- **Tkinter** (viene incluido con Python en Windows; no hace falta instalar nada extra)

## Instalación de Python

Si aún no tienes Python instalado:

1. Entra en [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Descarga la versión más reciente de Python 3 para Windows.
3. Ejecuta el instalador.
4. **Importante:** marca la casilla **“Add Python to PATH”** antes de pulsar *Install Now*.
5. Cuando termine, abre **PowerShell** o **Símbolo del sistema** y verifica:

```powershell
python --version
```

Deberías ver algo como `Python 3.12.x`.

## Cómo ejecutar la aplicación

### Opción A: Instalador para Windows (recomendado)

Si tienes el instalador `RenombradorArchivos_Setup.exe`:

1. Haz doble clic en **RenombradorArchivos_Setup.exe**.
2. Sigue el asistente (Siguiente → Instalar).
3. Opcional: marca **Crear un acceso directo en el escritorio**.
4. Al terminar, abre la app desde el menú Inicio o el escritorio.

No necesitas tener Python instalado en el PC.

### Opción B: Desde Python (desarrollo)

#### Desde Cursor (o cualquier terminal)

1. Abre la carpeta del proyecto en Cursor.
2. Abre la terminal integrada (**Terminal → New Terminal** o `` Ctrl+` ``).
3. Ejecuta:

```powershell
cd C:\Users\BRS\Documents\renombrador_archivos
python main.py
```

4. Se abrirá la ventana **“Renombrador de Archivos”**.

#### Desde el Explorador de archivos

1. Ve a la carpeta `renombrador_archivos`.
2. Haz clic derecho en un espacio vacío → **Abrir en Terminal** (o PowerShell).
3. Escribe `python main.py` y pulsa Enter.

## Uso paso a paso

### Renombrar un solo archivo

1. Pulsa **“Seleccionar archivos”** y elige un archivo.
2. Escribe el nuevo nombre **sin extensión** (por ejemplo: `factura_enero`).
3. Pulsa **“Vista previa”** y revisa el cambio propuesto.
4. Si todo está correcto, pulsa **“Renombrar”**.
5. Confirma cuando la aplicación te lo pida.

### Renombrar varios archivos en serie

1. Pulsa **“Seleccionar archivos”** y elige varios archivos (Ctrl+clic para seleccionar más de uno).
2. Escribe un **nombre base** (por ejemplo: `vacaciones`).
3. Activa la casilla **“Renombrar en serie”**.
4. Elige el **tipo de serie**:
   - **Numérica** → `vacaciones_001.jpg`, `vacaciones_002.jpg`
   - **Alfabética** → `vacaciones_a.jpg`, `vacaciones_b.jpg`
   - **Romana** → `vacaciones_i.jpg`, `vacaciones_ii.jpg`
5. Pulsa **“Vista previa”** para revisar los nombres generados.
6. Pulsa **“Renombrar”** y confirma.

### Opciones de nombre

- **Sin extensión:** el archivo renombrado no llevará `.pdf`, `.jpg`, etc.  
  Ejemplo: `documento.pdf` → `factura_enero`
- **Sin nombre base** (solo con serie): usa únicamente el sufijo (`001`, `a`, `i…`).  
  Ejemplo con extensión: `001.jpg`, `002.jpg`  
  Ejemplo sin extensión: `001`, `002`

### Limpiar y empezar de nuevo

- Pulsa **“Limpiar lista”** para vaciar la selección, el nombre y la vista previa.

## Ejemplos de renombrado

| Archivo original   | Nombre escrito   | Modo / Serie   | Resultado              |
|--------------------|------------------|----------------|------------------------|
| `documento.pdf`    | `factura_enero`  | Individual     | `factura_enero.pdf`    |
| `IMG_001.jpg`      | `foto`           | Individual     | `foto.jpg`             |
| `a.jpg`, `b.jpg`, `c.jpg` | `vacaciones` | Numérica       | `vacaciones_001.jpg`, `vacaciones_002.jpg`, `vacaciones_003.jpg` |
| `a.jpg`, `b.jpg`, `c.jpg` | `reporte`    | Alfabética     | `reporte_a.jpg`, `reporte_b.jpg`, `reporte_c.jpg` |
| `documento.pdf`    | `factura_enero`  | Sin extensión  | `factura_enero`        |
| `a.jpg`, `b.jpg`   | (vacío)          | Serie numérica, sin nombre base | `001.jpg`, `002.jpg` |
| `a.jpg`, `b.jpg`   | (vacío)          | Serie numérica, sin nombre base, sin extensión | `001`, `002` |

## Advertencias de seguridad

- **Haz una copia de seguridad** de archivos importantes antes de renombrarlos.
- **No renombres archivos del sistema** (por ejemplo, dentro de `C:\Windows`).
- La aplicación **solo cambia el nombre**; no mueve, borra ni modifica el contenido interno.
- Si un nombre de destino **ya existe**, la app te avisará y pedirá confirmación antes de sobrescribir.
- **Siempre revisa la vista previa** antes de confirmar el renombrado.
- Evita renombrar archivos que estén **abiertos en otro programa** (Word, Excel, etc.), ya que Windows puede bloquear el cambio.

## Errores comunes y soluciones

| Problema | Solución |
|----------|----------|
| `'python' no se reconoce como comando` | Reinstala Python marcando **Add Python to PATH**, o usa `py main.py` |
| `No module named 'tkinter'` | Reinstala Python y asegúrate de incluir **tcl/tk** (opción por defecto) |
| “Selecciona al menos un archivo” | Pulsa **Seleccionar archivos** antes de continuar |
| “Escribe un nombre válido” | Escribe un nombre sin dejar el campo vacío |
| Caracteres no permitidos | No uses: `< > : " / \ \| ? *` |
| Varios archivos sin modo serie | Activa **Renombrar en serie** o deja solo un archivo en la lista |
| Error al renombrar | Cierra el archivo si está abierto en otra aplicación e inténtalo de nuevo |
| El botón Renombrar está desactivado | Primero debes pulsar **Vista previa** |

## Crear el instalador para PC

Para generar el instalador `.exe` y distribuirlo a otros equipos:

### Requisitos (solo quien compila el instalador)

- Python 3 instalado
- **Inno Setup 6** (opcional pero recomendado): [https://jrsoftware.org/isdl.php](https://jrsoftware.org/isdl.php)

### Pasos

1. Abre PowerShell en la carpeta del proyecto.
2. Ejecuta:

```powershell
.\build_instalador.ps1
```

3. Al terminar obtendrás:
   - **Instalador:** `installer_salida\RenombradorArchivos_Setup.exe` ← distribuye este archivo
   - **Ejecutable portable:** `dist\RenombradorArchivos.exe` (funciona sin instalar)

### Qué incluye el instalador

- Asistente de instalación en español
- Acceso directo en el menú Inicio
- Opción de acceso directo en el escritorio
- Desinstalador desde Configuración de Windows

## Estructura del proyecto

```
renombrador_archivos/
├── main.py                  # Código principal de la aplicación
├── requirements.txt         # Sin dependencias externas (uso con Python)
├── requirements-build.txt   # Dependencias para crear el instalador
├── renombrador.spec         # Configuración de PyInstaller
├── installer.iss              # Configuración del instalador Inno Setup
├── build_instalador.ps1       # Script que genera todo automáticamente
├── dist/                      # Ejecutable generado (RenombradorArchivos.exe)
└── installer_salida/          # Instalador generado (RenombradorArchivos_Setup.exe)
```

## Licencia de uso

Proyecto de uso personal y educativo. Úsalo bajo tu propia responsabilidad con tus archivos.
