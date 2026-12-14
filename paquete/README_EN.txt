E-195 X-CRAFTS INSTALLER FOR TOUCH PORTAL  (v1.8, 12-12-2026)
=================================================================

PURPOSE

An easy way to build a touch console to manage the avionics of the
X-Plane simulator is the TOUCHPORTAL application.

This application connects a PC to one (or more) Android tablets and lets
you create custom pages with buttons to manage the aircraft (in this
case the X-Crafts E-195).

With this plugin (derived from the "Touch Portal X-Plane UDP" plugin,
version 2.7), you can manage most of the aircraft's parameters without
using the mouse (Autopilot, Speedbrakes, Electric and Engines,
Lights, Transponder, etc.)

Read the Installation Manual in the folder: Plugin_TP_E_195_XCrafts_v1.8\Manuales

Requirements:
  - X-Plane 12 with the X-Crafts E-195.
  - Touch Portal PRO installed on the PC (opened at least once) and on the tablet.
  - Internet connection only if XPPython3 is missing (the installer downloads it).

Installation:
  1. Unzip this whole zip (right-click > Extract All).
  2. Close X-Plane and Touch Portal. Touch Portal closes completely with
     right-click on its icon next to the Windows clock > Exit.
     (If they are open, the installer warns you and waits.)
  3. Double-click Instalar_E195.bat and follow what the window says
     (it first asks for the language: there are 8).

What it installs
  In X-Plane 12:
    - XPPython3, if you do not have it (Resources\plugins\XPPython3).
    - The script PI_TP_E195.py (Resources\plugins\PythonPlugins).
  In Touch Portal (%APPDATA%\TouchPortal):
    - The plugin Plugin-TP-UDP-Xplane-E195-X-Crafts.
    - The page icons and the icon pack «Icons E195».
    - The pages Initial & Lights, Autopilot, Electric & Engines,
      Flaps Autobrake Speedbrake, MCDU and EFB (folder «Xplane E195»).
    - The page «Menu X-Plane» (folder «Menu X-Plane»).
  Before changing anything it keeps a copy in
  %APPDATA%\TouchPortal\E195_copias_seguridad\<date>.

Afterwards
  1. Open Touch Portal. If it asks whether you trust the plugin, choose «Trust Always».
  2. Open X-Plane 12 and load the E-195.
  3. On the tablet set the page «Menu X-Plane» as the default page of
     Touch Portal and press «Embraer E-195».
  4. If you are updating from another version, fully close the Touch Portal
     app on the tablet and open it again.
  The manuals are in the folder «Manuales»: user manual and installation
  manual in 8 languages (ES, EN, FR, DE, IT, PT-PT, PT-BR, CA).

Uninstalling
  Double-click Desinstalar_E195.bat (with X-Plane and Touch Portal closed).
  It removes the E-195 script, plugin, pages and icons. XPPython3 only
  if you say so (answer Y = yes). What it removes is kept in
  %APPDATA%\TouchPortal\E195_copias_seguridad.

If something goes wrong
  - The installer window is saved in registro_instalacion.txt.
  - If the plugin does not appear in Touch Portal: Settings > Plug-ins > Import
    and choose archivos\touchportal\Plugin-TP-UDP-Xplane-E195-X-Crafts.tpp
  - If the icons are missing in the editor: double-click
    archivos\touchportal\Icons E195.tpi
  - To report a problem or suggest an improvement, use the file
    REPORTAR_PROBLEMAS_REPORT_ISSUES.txt.
