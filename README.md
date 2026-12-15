# Touch Portal pages and plugin for the X-Crafts E-195 (X-Plane 12)

**[English](#english) · [Español](#español)**

Free, unofficial Touch Portal console for the X-Crafts E-195 in X-Plane 12: six touch pages (Initial & Lights, Autopilot, Electric & Engines, Flaps Autobrake Speedbrake, MCDU and EFB) on an Android tablet, so you can fly the aircraft without the mouse.

| Autopilot | MCDU |
|---|---|
| ![Autopilot page](docs/capturas/PAGINA_autopilot.png) | ![MCDU page](docs/capturas/PAGINA_mcdu.png) |
| **Initial & Lights** | **Electric & Engines** |
| ![Initial & Lights page](docs/capturas/PAGINA_initial.png) | ![Electric & Engines page](docs/capturas/PAGINA_electric.png) |

---

## English

### Download

Get the latest version from **[Releases](../../releases/latest)**: the file is `Plugin_TP_E_195_XCrafts_v1.8.zip`.
Do not use the green "Code" button: it downloads the source, not the ready-to-install package.

### Requirements

- Windows 10 or 11 (tested with Windows 11 Pro and Touch Portal PRO 4.7).
- X-Plane 12 with the X-Crafts E-Jets Family (E-195).
- Touch Portal **PRO** on the PC (opened at least once) and the Touch Portal app on the tablet. The free version does not accept plugins.
- Internet only if XPPython3 is missing: the installer downloads it from its official site.

### Install

1. Unzip the whole zip (right-click > Extract All).
2. Close X-Plane and Touch Portal (right-click its icon next to the clock > Exit).
3. Double-click `Instalar_E195.bat` and follow the window. It speaks 8 languages and keeps a backup of everything it changes in `%APPDATA%\TouchPortal\E195_copias_seguridad`.
4. Open Touch Portal and accept the plugin with "Trust Always". Then open X-Plane with the E-195.
5. On the tablet, set the page "Menu X-Plane" as the default page and press "Embraer E-195".

The full user and installation manuals are inside the zip (folder `Manuales`) in 8 languages: ES, EN, FR, DE, IT, PT-PT, PT-BR and CA. To uninstall, run `Desinstalar_E195.bat`.

### Is it safe?

- Everything except the compiled plugin (`.exe`) is plain text or images, and all of it is in this repository: the installer scripts (`.bat`, `.ps1`), the X-Plane script, the pages and the icons.
- The `.exe` is built from the source in [`plugin-src`](plugin-src) with PyInstaller (see `plugin-src/COMPILAR_E195.txt`).
- Each release lists the SHA-256 of the zip. To check your download, open PowerShell in the folder and run:
  `Get-FileHash .\Plugin_TP_E_195_XCrafts_v1.8.zip -Algorithm SHA256`
- The `.exe` is not code-signed, so Windows SmartScreen may warn you the first time.

### Problems and suggestions

Open an [issue](../../issues) or write to **err117684@gmail.com**. Before writing, read `REPORTAR_PROBLEMAS_REPORT_ISSUES.txt`: it has a checklist and a template.

### What is in this repository

| Folder | Contents |
|---|---|
| [`paquete`](paquete) | The install package without the compiled plugin: installer, uninstaller, README files, X-Plane script `PI_TP_E195.py`, Touch Portal pages, icons and icon pack. |
| [`plugin-src`](plugin-src) | Source of the Touch Portal plugin v3.1, adapted from devleaks' plugin. |
| [`LICENCIA.txt`](LICENCIA.txt) | Credits and licence. |

### Credits and licence

Idea, management and direction: **Noname1176**. Code: Claude (Anthropic).

The plugin is an adaptation of [TouchPortal-X-Plane-UDP](https://github.com/devleaks/TouchPortal-X-Plane-UDP) by devleaks, which keeps its MIT licence. The rest of the package is free: it may be modified, and it may not be sold. See [`LICENCIA.txt`](LICENCIA.txt).

X-Plane belongs to Laminar Research, Touch Portal to Touch Portal and the E-Jets Family to X-Crafts. This is an unofficial project, not related to them.

---

## Español

### Descarga

Descarga la última versión desde **[Releases](../../releases/latest)**: el archivo es `Plugin_TP_E_195_XCrafts_v1.8.zip`.
No uses el botón verde «Code»: descarga el código fuente, no el paquete listo para instalar.

### Requisitos

- Windows 10 u 11 (probado con Windows 11 Pro y Touch Portal PRO 4.7).
- X-Plane 12 con la E-Jets Family de X-Crafts (E-195).
- Touch Portal **PRO** en el PC (abierto al menos una vez) y la app de Touch Portal en la tablet. La versión gratuita no admite plugins.
- Internet solo si falta XPPython3: el instalador lo descarga de su web oficial.

### Instalación

1. Descomprime el zip entero (botón derecho > Extraer todo).
2. Cierra X-Plane y Touch Portal (botón derecho en su icono junto al reloj > Exit).
3. Haz doble clic en `Instalar_E195.bat` y sigue la ventana. Habla 8 idiomas y guarda una copia de todo lo que cambia en `%APPDATA%\TouchPortal\E195_copias_seguridad`.
4. Abre Touch Portal y acepta el plugin con «Trust Always». Después abre X-Plane con el E-195.
5. En la tablet, pon la página «Menu X-Plane» como página por defecto y pulsa «Embraer E-195».

Los manuales completos de uso e instalación están dentro del zip (carpeta `Manuales`) en 8 idiomas: ES, EN, FR, DE, IT, PT-PT, PT-BR y CA. Para desinstalar, ejecuta `Desinstalar_E195.bat`.

### ¿Es seguro?

- Todo, salvo el plugin compilado (`.exe`), es texto o imágenes, y está en este repositorio: los scripts del instalador (`.bat`, `.ps1`), el script de X-Plane, las páginas y los iconos.
- El `.exe` se compila con PyInstaller a partir del código de [`plugin-src`](plugin-src) (mira `plugin-src/COMPILAR_E195.txt`).
- Cada versión publica el SHA-256 del zip. Para comprobar tu descarga, abre PowerShell en la carpeta y ejecuta:
  `Get-FileHash .\Plugin_TP_E_195_XCrafts_v1.8.zip -Algorithm SHA256`
- El `.exe` no está firmado, así que Windows SmartScreen puede avisarte la primera vez.

### Problemas y sugerencias

Abre un [issue](../../issues) o escribe a **err117684@gmail.com**. Antes, lee `REPORTAR_PROBLEMAS_REPORT_ISSUES.txt`: tiene una lista de comprobaciones y una plantilla.

### Qué hay en este repositorio

| Carpeta | Contenido |
|---|---|
| [`paquete`](paquete) | El paquete de instalación sin el plugin compilado: instalador, desinstalador, LEEME, script de X-Plane `PI_TP_E195.py`, páginas de Touch Portal, iconos y paquete de iconos. |
| [`plugin-src`](plugin-src) | Código del plugin de Touch Portal v3.1, adaptado del plugin de devleaks. |
| [`LICENCIA.txt`](LICENCIA.txt) | Créditos y licencia. |

### Créditos y licencia

Idea, gestión y dirección: **Noname1176**. Código: Claude (Anthropic).

El plugin es una adaptación de [TouchPortal-X-Plane-UDP](https://github.com/devleaks/TouchPortal-X-Plane-UDP), de devleaks, que mantiene su licencia MIT. El resto del paquete es gratuito: se puede modificar y se prohíbe su venta. Mira [`LICENCIA.txt`](LICENCIA.txt).

X-Plane es de Laminar Research, Touch Portal es de Touch Portal y la E-Jets Family es de X-Crafts. Es un proyecto no oficial, sin relación con ellos.
