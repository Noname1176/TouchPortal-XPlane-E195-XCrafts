# Instalador de las páginas de Touch Portal del E-195 X-Crafts (X-Plane 12)
# Versión 1.8. Lo lanza Instalar_E195.bat. Habla 8 idiomas: pregunta cuál al empezar.

$ErrorActionPreference = 'Stop'
$script:lang = 'es'
trap {
    Write-Host ''
    Write-Host ('  ' + ((T 'err_title') -f $_.Exception.Message)) -ForegroundColor Red
    Write-Host ('  ' + (T 'err_fin')) -ForegroundColor Red
    try { Stop-Transcript | Out-Null } catch {}
    Write-Host ''
    try { Read-Host ('  ' + (T 'salir')) | Out-Null } catch {}
    exit 10
}

# ------------------------------------------------------------------ Textos (8 idiomas)
$TXT = @{
  es = @{
    err_title = "ERROR: {0}"
    err_fin = "La instalación no se ha completado. Envía el archivo registro_instalacion.txt al autor."
    abierto = "{0} está abierto. Ciérralo del todo para seguir."
    pausa_cerrado = "Cuando esté cerrado (pulsa Intro)"
    titulo = "Instalador E-195 X-Crafts para Touch Portal  (v{0})"
    intro1 = "Este programa instala:"
    intro2 = "  - en X-Plane 12: XPPython3 (si falta) y el script PI_TP_E195.py"
    intro3 = "  - en Touch Portal: el plugin del E-195, sus iconos, sus 6 páginas y la página «Menu X-Plane»"
    intro4 = "Antes de copiar nada guarda una copia de lo que ya tengas."
    s1 = "1. Buscando X-Plane 12"
    varias = "He encontrado varias instalaciones de X-Plane 12:"
    numero = "Escribe el número de la que usas"
    no_xp = "No encuentro X-Plane 12. Elige su carpeta (la que contiene X-Plane.exe)."
    dlg = "Carpeta de X-Plane 12 (la que contiene X-Plane.exe)"
    xp_invalido = "No se ha elegido una carpeta de X-Plane 12 válida: me salto la parte de X-Plane."
    xp_ok = "X-Plane 12 en: {0}"
    xp_sal = "Sal de X-Plane antes de seguir."
    s2 = "2. XPPython3"
    xp3_ya = "XPPython3 ya está instalado."
    xp3_desc = "XPPython3 no está instalado. Lo descargo de su web oficial..."
    xp3_sinxpl = "El zip descargado no contiene XPPython3.xpl"
    xp3_ok = "XPPython3 instalado."
    xp3_nocopia = "No se ha podido copiar XPPython3"
    xp3_fallo = "No he podido instalar XPPython3 ({0})."
    xp3_mano = "Instálalo a mano: https://xppython3.readthedocs.io  (descomprime el zip en X-Plane 12\Resources\plugins)."
    s3 = "3. Script PI_TP_E195.py"
    sueltos = "Apartados {0} scripts antiguos en PythonPlugins\E195_scripts_sueltos_antiguos."
    script_aldia = "El script ya estaba al día."
    script_ok = "Script copiado en Resources\plugins\PythonPlugins."
    s4 = "4. Touch Portal"
    tp_no1 = "Touch Portal no está instalado en este PC (o no se ha abierto nunca)."
    tp_no2 = "Instálalo desde https://www.touch-portal.com , ábrelo una vez, ciérralo y vuelve a ejecutar este instalador."
    tp_cerrar = "Para cerrarlo de verdad: botón derecho en su icono junto al reloj de Windows > Exit."
    plugin_ok = "Plugin {0} instalado."
    iconos_ok = "Iconos de las páginas: {0} copiados."
    iconos_conf = "{0} iconos ya existían con otro dibujo y no los he tocado."
    pack_ok = "Paquete de iconos «Icons E195» instalado."
    paginas_ok = "Páginas copiadas en la carpeta «{0}»."
    fin = "Terminado"
    copia = "Copia de lo que había antes: {0}"
    avisos = "Revisa estos avisos:"
    pasos = "Siguientes pasos:"
    paso1 = "  1. Abre Touch Portal. Si pregunta si confías en el plugin del E-195, elige «Trust Always»."
    paso2 = "  2. Abre X-Plane 12 y carga el E-195 de X-Crafts (la primera vez XPPython3 puede tardar un poco)."
    paso3 = "  3. En la tablet, pon la página «Menu X-Plane» como página por defecto (default) de Touch Portal y pulsa «Embraer E-195»."
    paso3b = "  Si actualizas desde otra versión, cierra del todo la app de Touch Portal en la tablet y ábrela de nuevo."
    paso4 = "  Si Windows pregunta por el cortafuegos al abrir X-Plane, permite las redes privadas (lo usan la MCDU y el EFB)."
    paso5 = "  Los manuales (PDF, 8 idiomas) están en la carpeta Manuales, junto a este instalador."
    salir = "Pulsa Intro para cerrar esta ventana"
    xp3_copia = "Descomprimiendo y copiando XPPython3..."
    xp3_descomp = "Descomprimiendo XPPython3..."
    xp3_inst = "Copiando XPPython3 en X-Plane..."
  }
  ca = @{
    err_title = "ERROR: {0}"
    err_fin = "La instal·lació no s'ha completat. Envia el fitxer registro_instalacion.txt a l'autor."
    abierto = "{0} és obert. Tanca'l del tot per continuar."
    pausa_cerrado = "Quan estigui tancat (prem Retorn)"
    titulo = "Instal·lador E-195 X-Crafts per a Touch Portal  (v{0})"
    intro1 = "Aquest programa instal·la:"
    intro2 = "  - a X-Plane 12: XPPython3 (si falta) i l'script PI_TP_E195.py"
    intro3 = "  - a Touch Portal: el plugin de l'E-195, les seves icones, les seves 6 pàgines i la pàgina «Menu X-Plane»"
    intro4 = "Abans de copiar res desa una còpia del que ja tinguis."
    s1 = "1. Buscant X-Plane 12"
    varias = "He trobat diverses instal·lacions d'X-Plane 12:"
    numero = "Escriu el número de la que fas servir"
    no_xp = "No trobo X-Plane 12. Tria la seva carpeta (la que conté X-Plane.exe)."
    dlg = "Carpeta d'X-Plane 12 (la que conté X-Plane.exe)"
    xp_invalido = "No s'ha triat una carpeta d'X-Plane 12 vàlida: em salto la part d'X-Plane."
    xp_ok = "X-Plane 12 a: {0}"
    xp_sal = "Surt d'X-Plane abans de continuar."
    s2 = "2. XPPython3"
    xp3_ya = "XPPython3 ja està instal·lat."
    xp3_desc = "XPPython3 no està instal·lat. El descarrego del seu web oficial..."
    xp3_sinxpl = "El zip descarregat no conté XPPython3.xpl"
    xp3_ok = "XPPython3 instal·lat."
    xp3_nocopia = "No s'ha pogut copiar XPPython3"
    xp3_fallo = "No he pogut instal·lar XPPython3 ({0})."
    xp3_mano = "Instal·la'l a mà: https://xppython3.readthedocs.io  (descomprimeix el zip a X-Plane 12\Resources\plugins)."
    s3 = "3. Script PI_TP_E195.py"
    sueltos = "Apartats {0} scripts antics a PythonPlugins\E195_scripts_sueltos_antiguos."
    script_aldia = "L'script ja estava al dia."
    script_ok = "Script copiat a Resources\plugins\PythonPlugins."
    s4 = "4. Touch Portal"
    tp_no1 = "Touch Portal no està instal·lat en aquest PC (o no s'ha obert mai)."
    tp_no2 = "Instal·la'l des de https://www.touch-portal.com , obre'l una vegada, tanca'l i torna a executar aquest instal·lador."
    tp_cerrar = "Per tancar-lo de debò: botó dret a la seva icona al costat del rellotge de Windows > Exit."
    plugin_ok = "Plugin {0} instal·lat."
    iconos_ok = "Icones de les pàgines: {0} copiades."
    iconos_conf = "{0} icones ja existien amb un altre dibuix i no les he tocat."
    pack_ok = "Paquet d'icones «Icons E195» instal·lat."
    paginas_ok = "Pàgines copiades a la carpeta «{0}»."
    fin = "Acabat"
    copia = "Còpia del que hi havia abans: {0}"
    avisos = "Revisa aquests avisos:"
    pasos = "Passos següents:"
    paso1 = "  1. Obre Touch Portal. Si pregunta si confies en el plugin de l'E-195, tria «Trust Always»."
    paso2 = "  2. Obre X-Plane 12 i carrega l'E-195 d'X-Crafts (la primera vegada XPPython3 pot trigar una mica)."
    paso3 = "  3. A la tauleta, posa la pàgina «Menu X-Plane» com a pàgina per defecte (default) de Touch Portal i prem «Embraer E-195»."
    paso3b = "  Si actualitzes des d'una altra versió, tanca del tot l'app de Touch Portal a la tauleta i torna-la a obrir."
    paso4 = "  Si Windows pregunta pel tallafoc en obrir X-Plane, permet les xarxes privades (ho fan servir la MCDU i l'EFB)."
    paso5 = "  Els manuals (PDF, 8 idiomes) són a la carpeta Manuales, al costat d'aquest instal·lador."
    salir = "Prem Retorn per tancar aquesta finestra"
    xp3_copia = "Descomprimint i copiant XPPython3..."
    xp3_descomp = "Descomprimint XPPython3..."
    xp3_inst = "Copiant XPPython3 a X-Plane..."
  }
  fr = @{
    err_title = "ERREUR : {0}"
    err_fin = "L'installation n'est pas terminée. Envoyez le fichier registro_instalacion.txt à l'auteur."
    abierto = "{0} est ouvert. Fermez-le complètement pour continuer."
    pausa_cerrado = "Quand il est fermé (appuyez sur Entrée)"
    titulo = "Installateur E-195 X-Crafts pour Touch Portal  (v{0})"
    intro1 = "Ce programme installe :"
    intro2 = "  - dans X-Plane 12 : XPPython3 (s'il manque) et le script PI_TP_E195.py"
    intro3 = "  - dans Touch Portal : le plugin de l'E-195, ses icônes, ses 6 pages et la page « Menu X-Plane »"
    intro4 = "Avant de copier quoi que ce soit, il garde une copie de ce que vous avez déjà."
    s1 = "1. Recherche de X-Plane 12"
    varias = "J'ai trouvé plusieurs installations de X-Plane 12 :"
    numero = "Tapez le numéro de celle que vous utilisez"
    no_xp = "Je ne trouve pas X-Plane 12. Choisissez son dossier (celui qui contient X-Plane.exe)."
    dlg = "Dossier de X-Plane 12 (celui qui contient X-Plane.exe)"
    xp_invalido = "Aucun dossier X-Plane 12 valide choisi : je saute la partie X-Plane."
    xp_ok = "X-Plane 12 dans : {0}"
    xp_sal = "Quittez X-Plane avant de continuer."
    s2 = "2. XPPython3"
    xp3_ya = "XPPython3 est déjà installé."
    xp3_desc = "XPPython3 n'est pas installé. Je le télécharge depuis son site officiel..."
    xp3_sinxpl = "Le zip téléchargé ne contient pas XPPython3.xpl"
    xp3_ok = "XPPython3 installé."
    xp3_nocopia = "Impossible de copier XPPython3"
    xp3_fallo = "Je n'ai pas pu installer XPPython3 ({0})."
    xp3_mano = "Installez-le à la main : https://xppython3.readthedocs.io  (décompressez le zip dans X-Plane 12\Resources\plugins)."
    s3 = "3. Script PI_TP_E195.py"
    sueltos = "{0} anciens scripts mis de côté dans PythonPlugins\E195_scripts_sueltos_antiguos."
    script_aldia = "Le script était déjà à jour."
    script_ok = "Script copié dans Resources\plugins\PythonPlugins."
    s4 = "4. Touch Portal"
    tp_no1 = "Touch Portal n'est pas installé sur ce PC (ou n'a jamais été ouvert)."
    tp_no2 = "Installez-le depuis https://www.touch-portal.com , ouvrez-le une fois, fermez-le et relancez cet installateur."
    tp_cerrar = "Pour le fermer vraiment : clic droit sur son icône près de l'horloge de Windows > Exit."
    plugin_ok = "Plugin {0} installé."
    iconos_ok = "Icônes des pages : {0} copiées."
    iconos_conf = "{0} icônes existaient déjà avec un autre dessin et je ne les ai pas touchées."
    pack_ok = "Pack d'icônes « Icons E195 » installé."
    paginas_ok = "Pages copiées dans le dossier « {0} »."
    fin = "Terminé"
    copia = "Copie de ce qu'il y avait avant : {0}"
    avisos = "Vérifiez ces avertissements :"
    pasos = "Étapes suivantes :"
    paso1 = "  1. Ouvrez Touch Portal. S'il demande si vous faites confiance au plugin de l'E-195, choisissez « Trust Always »."
    paso2 = "  2. Ouvrez X-Plane 12 et chargez l'E-195 de X-Crafts (la première fois XPPython3 peut prendre un peu de temps)."
    paso3 = "  3. Sur la tablette, mettez la page « Menu X-Plane » comme page par défaut (default) de Touch Portal et appuyez sur « Embraer E-195 »."
    paso3b = "  Si vous mettez à jour depuis une autre version, fermez complètement l'app Touch Portal sur la tablette et rouvrez-la."
    paso4 = "  Si Windows pose une question sur le pare-feu à l'ouverture de X-Plane, autorisez les réseaux privés (la MCDU et l'EFB en ont besoin)."
    paso5 = "  Les manuels (PDF, 8 langues) sont dans le dossier Manuales, à côté de cet installateur."
    salir = "Appuyez sur Entrée pour fermer cette fenêtre"
    xp3_copia = "Décompression et copie de XPPython3..."
    xp3_descomp = "Décompression de XPPython3..."
    xp3_inst = "Copie de XPPython3 dans X-Plane..."
  }
  en = @{
    err_title = "ERROR: {0}"
    err_fin = "The installation did not finish. Send the file registro_instalacion.txt to the author."
    abierto = "{0} is open. Close it completely to continue."
    pausa_cerrado = "When it is closed (press Enter)"
    titulo = "E-195 X-Crafts installer for Touch Portal  (v{0})"
    intro1 = "This program installs:"
    intro2 = "  - in X-Plane 12: XPPython3 (if missing) and the script PI_TP_E195.py"
    intro3 = "  - in Touch Portal: the E-195 plugin, its icons, its 6 pages and the «Menu X-Plane» page"
    intro4 = "Before copying anything it keeps a copy of what you already have."
    s1 = "1. Looking for X-Plane 12"
    varias = "I found several X-Plane 12 installations:"
    numero = "Type the number of the one you use"
    no_xp = "I cannot find X-Plane 12. Choose its folder (the one that contains X-Plane.exe)."
    dlg = "X-Plane 12 folder (the one that contains X-Plane.exe)"
    xp_invalido = "No valid X-Plane 12 folder was chosen: skipping the X-Plane part."
    xp_ok = "X-Plane 12 in: {0}"
    xp_sal = "Quit X-Plane before continuing."
    s2 = "2. XPPython3"
    xp3_ya = "XPPython3 is already installed."
    xp3_desc = "XPPython3 is not installed. Downloading it from its official website..."
    xp3_sinxpl = "The downloaded zip does not contain XPPython3.xpl"
    xp3_ok = "XPPython3 installed."
    xp3_nocopia = "XPPython3 could not be copied"
    xp3_fallo = "I could not install XPPython3 ({0})."
    xp3_mano = "Install it by hand: https://xppython3.readthedocs.io  (unzip it into X-Plane 12\Resources\plugins)."
    s3 = "3. Script PI_TP_E195.py"
    sueltos = "{0} old scripts moved to PythonPlugins\E195_scripts_sueltos_antiguos."
    script_aldia = "The script was already up to date."
    script_ok = "Script copied to Resources\plugins\PythonPlugins."
    s4 = "4. Touch Portal"
    tp_no1 = "Touch Portal is not installed on this PC (or has never been opened)."
    tp_no2 = "Install it from https://www.touch-portal.com , open it once, close it and run this installer again."
    tp_cerrar = "To really close it: right-click its icon next to the Windows clock > Exit."
    plugin_ok = "Plugin {0} installed."
    iconos_ok = "Page icons: {0} copied."
    iconos_conf = "{0} icons already existed with a different picture and I left them alone."
    pack_ok = "Icon pack «Icons E195» installed."
    paginas_ok = "Pages copied to the folder «{0}»."
    fin = "Finished"
    copia = "Copy of what was there before: {0}"
    avisos = "Check these warnings:"
    pasos = "Next steps:"
    paso1 = "  1. Open Touch Portal. If it asks whether you trust the E-195 plugin, choose «Trust Always»."
    paso2 = "  2. Open X-Plane 12 and load the X-Crafts E-195 (the first time XPPython3 may take a little longer)."
    paso3 = "  3. On the tablet, set the page «Menu X-Plane» as the default page of Touch Portal and press «Embraer E-195»."
    paso3b = "  If you are updating from another version, fully close the Touch Portal app on the tablet and open it again."
    paso4 = "  If Windows asks about the firewall when X-Plane opens, allow private networks (the MCDU and the EFB use it)."
    paso5 = "  The manuals (PDF, 8 languages) are in the Manuales folder, next to this installer."
    salir = "Press Enter to close this window"
    xp3_copia = "Unzipping and copying XPPython3..."
    xp3_descomp = "Unzipping XPPython3..."
    xp3_inst = "Copying XPPython3 into X-Plane..."
  }
}
$TXT.de = @{
    err_title = "FEHLER: {0}"
    err_fin = "Die Installation wurde nicht abgeschlossen. Senden Sie die Datei registro_instalacion.txt an den Autor."
    abierto = "{0} ist geöffnet. Schließen Sie es vollständig, um fortzufahren."
    pausa_cerrado = "Wenn es geschlossen ist (Eingabetaste drücken)"
    titulo = "E-195 X-Crafts Installationsprogramm für Touch Portal  (v{0})"
    intro1 = "Dieses Programm installiert:"
    intro2 = "  - in X-Plane 12: XPPython3 (falls es fehlt) und das Skript PI_TP_E195.py"
    intro3 = "  - in Touch Portal: das E-195-Plugin, seine Symbole, seine 6 Seiten und die Seite »Menu X-Plane«"
    intro4 = "Bevor es etwas kopiert, sichert es, was Sie schon haben."
    s1 = "1. X-Plane 12 wird gesucht"
    varias = "Ich habe mehrere X-Plane-12-Installationen gefunden:"
    numero = "Geben Sie die Nummer der verwendeten ein"
    no_xp = "Ich finde X-Plane 12 nicht. Wählen Sie seinen Ordner (den mit X-Plane.exe)."
    dlg = "X-Plane-12-Ordner (der mit X-Plane.exe)"
    xp_invalido = "Kein gültiger X-Plane-12-Ordner gewählt: der X-Plane-Teil wird übersprungen."
    xp_ok = "X-Plane 12 in: {0}"
    xp_sal = "Beenden Sie X-Plane, bevor Sie fortfahren."
    s2 = "2. XPPython3"
    xp3_ya = "XPPython3 ist bereits installiert."
    xp3_desc = "XPPython3 ist nicht installiert. Ich lade es von der offiziellen Website herunter..."
    xp3_sinxpl = "Die heruntergeladene Zip-Datei enthält kein XPPython3.xpl"
    xp3_ok = "XPPython3 installiert."
    xp3_nocopia = "XPPython3 konnte nicht kopiert werden"
    xp3_fallo = "XPPython3 konnte nicht installiert werden ({0})."
    xp3_mano = "Installieren Sie es von Hand: https://xppython3.readthedocs.io  (Zip in X-Plane 12\Resources\plugins entpacken)."
    s3 = "3. Skript PI_TP_E195.py"
    sueltos = "{0} alte Skripte nach PythonPlugins\E195_scripts_sueltos_antiguos verschoben."
    script_aldia = "Das Skript war schon aktuell."
    script_ok = "Skript nach Resources\plugins\PythonPlugins kopiert."
    s4 = "4. Touch Portal"
    tp_no1 = "Touch Portal ist auf diesem PC nicht installiert (oder wurde nie geöffnet)."
    tp_no2 = "Installieren Sie es von https://www.touch-portal.com , öffnen Sie es einmal, schließen Sie es und starten Sie dieses Programm erneut."
    tp_cerrar = "Zum wirklichen Schließen: Rechtsklick auf das Symbol neben der Windows-Uhr > Exit."
    plugin_ok = "Plugin {0} installiert."
    iconos_ok = "Seitensymbole: {0} kopiert."
    iconos_conf = "{0} Symbole gab es schon mit anderem Bild; ich habe sie nicht verändert."
    pack_ok = "Symbolpaket »Icons E195« installiert."
    paginas_ok = "Seiten in den Ordner »{0}« kopiert."
    fin = "Fertig"
    copia = "Kopie des vorherigen Stands: {0}"
    avisos = "Prüfen Sie diese Warnungen:"
    pasos = "Nächste Schritte:"
    paso1 = "  1. Öffnen Sie Touch Portal. Fragt es, ob Sie dem E-195-Plugin vertrauen, wählen Sie »Trust Always«."
    paso2 = "  2. Öffnen Sie X-Plane 12 und laden Sie die E-195 von X-Crafts (beim ersten Mal kann XPPython3 etwas dauern)."
    paso3 = "  3. Legen Sie auf dem Tablet die Seite »Menu X-Plane« als Standardseite (default) von Touch Portal fest und drücken Sie »Embraer E-195«."
    paso3b = "  Wenn Sie von einer anderen Version aktualisieren, schließen Sie die Touch-Portal-App auf dem Tablet ganz und öffnen Sie sie neu."
    paso4 = "  Fragt Windows beim Öffnen von X-Plane nach der Firewall, erlauben Sie private Netzwerke (MCDU und EFB brauchen das)."
    paso5 = "  Die Handbücher (PDF, 8 Sprachen) sind im Ordner Manuales neben diesem Installationsprogramm."
    salir = "Drücken Sie die Eingabetaste, um dieses Fenster zu schließen"
    xp3_copia = "XPPython3 wird entpackt und kopiert..."
    xp3_descomp = "XPPython3 wird entpackt..."
    xp3_inst = "XPPython3 wird in X-Plane kopiert..."
}
$TXT.it = @{
    err_title = "ERRORE: {0}"
    err_fin = "L'installazione non è stata completata. Invia il file registro_instalacion.txt all'autore."
    abierto = "{0} è aperto. Chiudilo del tutto per continuare."
    pausa_cerrado = "Quando è chiuso (premi Invio)"
    titulo = "Programma di installazione E-195 X-Crafts per Touch Portal  (v{0})"
    intro1 = "Questo programma installa:"
    intro2 = "  - in X-Plane 12: XPPython3 (se manca) e lo script PI_TP_E195.py"
    intro3 = "  - in Touch Portal: il plugin dell'E-195, le sue icone, le sue 6 pagine e la pagina «Menu X-Plane»"
    intro4 = "Prima di copiare qualcosa salva una copia di quello che hai già."
    s1 = "1. Ricerca di X-Plane 12"
    varias = "Ho trovato più installazioni di X-Plane 12:"
    numero = "Scrivi il numero di quella che usi"
    no_xp = "Non trovo X-Plane 12. Scegli la sua cartella (quella che contiene X-Plane.exe)."
    dlg = "Cartella di X-Plane 12 (quella che contiene X-Plane.exe)"
    xp_invalido = "Non è stata scelta una cartella di X-Plane 12 valida: salto la parte di X-Plane."
    xp_ok = "X-Plane 12 in: {0}"
    xp_sal = "Esci da X-Plane prima di continuare."
    s2 = "2. XPPython3"
    xp3_ya = "XPPython3 è già installato."
    xp3_desc = "XPPython3 non è installato. Lo scarico dal suo sito ufficiale..."
    xp3_sinxpl = "Lo zip scaricato non contiene XPPython3.xpl"
    xp3_ok = "XPPython3 installato."
    xp3_nocopia = "Non è stato possibile copiare XPPython3"
    xp3_fallo = "Non sono riuscito a installare XPPython3 ({0})."
    xp3_mano = "Installalo a mano: https://xppython3.readthedocs.io  (decomprimi lo zip in X-Plane 12\Resources\plugins)."
    s3 = "3. Script PI_TP_E195.py"
    sueltos = "{0} vecchi script spostati in PythonPlugins\E195_scripts_sueltos_antiguos."
    script_aldia = "Lo script era già aggiornato."
    script_ok = "Script copiato in Resources\plugins\PythonPlugins."
    s4 = "4. Touch Portal"
    tp_no1 = "Touch Portal non è installato su questo PC (o non è mai stato aperto)."
    tp_no2 = "Installalo da https://www.touch-portal.com , aprilo una volta, chiudilo ed esegui di nuovo questo programma."
    tp_cerrar = "Per chiuderlo davvero: tasto destro sulla sua icona vicino all'orologio di Windows > Exit."
    plugin_ok = "Plugin {0} installato."
    iconos_ok = "Icone delle pagine: {0} copiate."
    iconos_conf = "{0} icone esistevano già con un altro disegno e non le ho toccate."
    pack_ok = "Pacchetto di icone «Icons E195» installato."
    paginas_ok = "Pagine copiate nella cartella «{0}»."
    fin = "Finito"
    copia = "Copia di ciò che c'era prima: {0}"
    avisos = "Controlla questi avvisi:"
    pasos = "Passi successivi:"
    paso1 = "  1. Apri Touch Portal. Se chiede se ti fidi del plugin dell'E-195, scegli «Trust Always»."
    paso2 = "  2. Apri X-Plane 12 e carica l'E-195 di X-Crafts (la prima volta XPPython3 può richiedere un po' di tempo)."
    paso3 = "  3. Sul tablet, imposta la pagina «Menu X-Plane» come pagina predefinita (default) di Touch Portal e premi «Embraer E-195»."
    paso3b = "  Se aggiorni da un'altra versione, chiudi del tutto l'app Touch Portal sul tablet e riaprila."
    paso4 = "  Se Windows chiede del firewall all'apertura di X-Plane, consenti le reti private (serve alla MCDU e all'EFB)."
    paso5 = "  I manuali (PDF, 8 lingue) sono nella cartella Manuales, accanto a questo programma."
    salir = "Premi Invio per chiudere questa finestra"
    xp3_copia = "Decompressione e copia di XPPython3..."
    xp3_descomp = "Decompressione di XPPython3..."
    xp3_inst = "Copia di XPPython3 in X-Plane..."
}
$TXT.pt = @{
    err_title = "ERRO: {0}"
    err_fin = "A instalação não foi concluída. Envie o ficheiro registro_instalacion.txt ao autor."
    abierto = "{0} está aberto. Feche-o por completo para continuar."
    pausa_cerrado = "Quando estiver fechado (prima Enter)"
    titulo = "Instalador E-195 X-Crafts para Touch Portal  (v{0})"
    intro1 = "Este programa instala:"
    intro2 = "  - no X-Plane 12: o XPPython3 (se faltar) e o script PI_TP_E195.py"
    intro3 = "  - no Touch Portal: o plugin do E-195, os seus ícones, as suas 6 páginas e a página «Menu X-Plane»"
    intro4 = "Antes de copiar alguma coisa guarda uma cópia do que já tem."
    s1 = "1. A procurar o X-Plane 12"
    varias = "Encontrei várias instalações do X-Plane 12:"
    numero = "Escreva o número da que usa"
    no_xp = "Não encontro o X-Plane 12. Escolha a sua pasta (a que contém X-Plane.exe)."
    dlg = "Pasta do X-Plane 12 (a que contém X-Plane.exe)"
    xp_invalido = "Não foi escolhida uma pasta do X-Plane 12 válida: salto a parte do X-Plane."
    xp_ok = "X-Plane 12 em: {0}"
    xp_sal = "Saia do X-Plane antes de continuar."
    s2 = "2. XPPython3"
    xp3_ya = "O XPPython3 já está instalado."
    xp3_desc = "O XPPython3 não está instalado. Vou descarregá-lo do site oficial..."
    xp3_sinxpl = "O zip descarregado não contém XPPython3.xpl"
    xp3_ok = "XPPython3 instalado."
    xp3_nocopia = "Não foi possível copiar o XPPython3"
    xp3_fallo = "Não consegui instalar o XPPython3 ({0})."
    xp3_mano = "Instale-o à mão: https://xppython3.readthedocs.io  (descomprima o zip em X-Plane 12\Resources\plugins)."
    s3 = "3. Script PI_TP_E195.py"
    sueltos = "{0} scripts antigos movidos para PythonPlugins\E195_scripts_sueltos_antiguos."
    script_aldia = "O script já estava atualizado."
    script_ok = "Script copiado para Resources\plugins\PythonPlugins."
    s4 = "4. Touch Portal"
    tp_no1 = "O Touch Portal não está instalado neste PC (ou nunca foi aberto)."
    tp_no2 = "Instale-o a partir de https://www.touch-portal.com , abra-o uma vez, feche-o e volte a executar este instalador."
    tp_cerrar = "Para o fechar mesmo: botão direito no ícone junto ao relógio do Windows > Exit."
    plugin_ok = "Plugin {0} instalado."
    iconos_ok = "Ícones das páginas: {0} copiados."
    iconos_conf = "{0} ícones já existiam com outro desenho e não lhes toquei."
    pack_ok = "Pacote de ícones «Icons E195» instalado."
    paginas_ok = "Páginas copiadas para a pasta «{0}»."
    fin = "Concluído"
    copia = "Cópia do que havia antes: {0}"
    avisos = "Reveja estes avisos:"
    pasos = "Passos seguintes:"
    paso1 = "  1. Abra o Touch Portal. Se perguntar se confia no plugin do E-195, escolha «Trust Always»."
    paso2 = "  2. Abra o X-Plane 12 e carregue o E-195 da X-Crafts (da primeira vez o XPPython3 pode demorar um pouco)."
    paso3 = "  3. No tablet, defina a página «Menu X-Plane» como página predefinida (default) do Touch Portal e prima «Embraer E-195»."
    paso3b = "  Se atualizar a partir de outra versão, feche completamente a app do Touch Portal no tablet e volte a abri-la."
    paso4 = "  Se o Windows perguntar pela firewall ao abrir o X-Plane, permita as redes privadas (a MCDU e o EFB usam-nas)."
    paso5 = "  Os manuais (PDF, 8 idiomas) estão na pasta Manuales, junto a este instalador."
    salir = "Prima Enter para fechar esta janela"
    xp3_copia = "A descomprimir e copiar o XPPython3..."
    xp3_descomp = "A descomprimir o XPPython3..."
    xp3_inst = "A copiar o XPPython3 para o X-Plane..."
}
$TXT.br = @{
    err_title = "ERRO: {0}"
    err_fin = "A instalação não foi concluída. Envie o arquivo registro_instalacion.txt ao autor."
    abierto = "{0} está aberto. Feche-o por completo para continuar."
    pausa_cerrado = "Quando estiver fechado (pressione Enter)"
    titulo = "Instalador E-195 X-Crafts para Touch Portal  (v{0})"
    intro1 = "Este programa instala:"
    intro2 = "  - no X-Plane 12: o XPPython3 (se faltar) e o script PI_TP_E195.py"
    intro3 = "  - no Touch Portal: o plugin do E-195, seus ícones, suas 6 páginas e a página «Menu X-Plane»"
    intro4 = "Antes de copiar qualquer coisa, guarda uma cópia do que você já tem."
    s1 = "1. Procurando o X-Plane 12"
    varias = "Encontrei várias instalações do X-Plane 12:"
    numero = "Digite o número da que você usa"
    no_xp = "Não encontro o X-Plane 12. Escolha a pasta dele (a que contém X-Plane.exe)."
    dlg = "Pasta do X-Plane 12 (a que contém X-Plane.exe)"
    xp_invalido = "Nenhuma pasta válida do X-Plane 12 foi escolhida: pulo a parte do X-Plane."
    xp_ok = "X-Plane 12 em: {0}"
    xp_sal = "Saia do X-Plane antes de continuar."
    s2 = "2. XPPython3"
    xp3_ya = "O XPPython3 já está instalado."
    xp3_desc = "O XPPython3 não está instalado. Baixando do site oficial..."
    xp3_sinxpl = "O zip baixado não contém XPPython3.xpl"
    xp3_ok = "XPPython3 instalado."
    xp3_nocopia = "Não foi possível copiar o XPPython3"
    xp3_fallo = "Não consegui instalar o XPPython3 ({0})."
    xp3_mano = "Instale manualmente: https://xppython3.readthedocs.io  (descompacte o zip em X-Plane 12\Resources\plugins)."
    s3 = "3. Script PI_TP_E195.py"
    sueltos = "{0} scripts antigos movidos para PythonPlugins\E195_scripts_sueltos_antiguos."
    script_aldia = "O script já estava atualizado."
    script_ok = "Script copiado para Resources\plugins\PythonPlugins."
    s4 = "4. Touch Portal"
    tp_no1 = "O Touch Portal não está instalado neste PC (ou nunca foi aberto)."
    tp_no2 = "Instale a partir de https://www.touch-portal.com , abra uma vez, feche e execute este instalador de novo."
    tp_cerrar = "Para fechar de verdade: botão direito no ícone ao lado do relógio do Windows > Exit."
    plugin_ok = "Plugin {0} instalado."
    iconos_ok = "Ícones das páginas: {0} copiados."
    iconos_conf = "{0} ícones já existiam com outro desenho e não mexi neles."
    pack_ok = "Pacote de ícones «Icons E195» instalado."
    paginas_ok = "Páginas copiadas para a pasta «{0}»."
    fin = "Concluído"
    copia = "Cópia do que havia antes: {0}"
    avisos = "Revise estes avisos:"
    pasos = "Próximos passos:"
    paso1 = "  1. Abra o Touch Portal. Se ele perguntar se você confia no plugin do E-195, escolha «Trust Always»."
    paso2 = "  2. Abra o X-Plane 12 e carregue o E-195 da X-Crafts (na primeira vez o XPPython3 pode demorar um pouco)."
    paso3 = "  3. No tablet, defina a página «Menu X-Plane» como página padrão (default) do Touch Portal e toque em «Embraer E-195»."
    paso3b = "  Se você estiver atualizando de outra versão, feche totalmente o app do Touch Portal no tablet e abra de novo."
    paso4 = "  Se o Windows perguntar sobre o firewall ao abrir o X-Plane, permita as redes privadas (a MCDU e o EFB usam)."
    paso5 = "  Os manuais (PDF, 8 idiomas) estão na pasta Manuales, ao lado deste instalador."
    salir = "Pressione Enter para fechar esta janela"
    xp3_copia = "Descompactando e copiando o XPPython3..."
    xp3_descomp = "Descompactando o XPPython3..."
    xp3_inst = "Copiando o XPPython3 para o X-Plane..."
}

function T($k) {
    $v = $TXT[$script:lang][$k]
    if ($null -eq $v) { $v = $TXT['en'][$k] }
    return $v
}

$ProgressPreference = 'SilentlyContinue'
$VERSION = '1.8'
$URL_XPPYTHON3 = 'https://maps.avnwx.com/data/x-plane/xp3-win32.zip'
$PLUGIN = 'Plugin-TP-UDP-Xplane-E195-X-Crafts'
$PAGINAS = 'Xplane E195'

$raiz = Split-Path -Parent $PSScriptRoot      # carpeta del instalador
$arch = $PSScriptRoot                         # carpeta "archivos"
$fecha = Get-Date -Format 'yyyyMMdd_HHmmss'
$avisos = New-Object System.Collections.ArrayList

try { Start-Transcript -Path (Join-Path $raiz 'registro_instalacion.txt') -Force | Out-Null } catch {}

# ------------------------------------------------------------------ Idioma
$IDIOMAS = @(
    @('es', 'Español'), @('ca', 'Català'), @('fr', 'Français'), @('en', 'English'),
    @('de', 'Deutsch'), @('it', 'Italiano'), @('pt', 'Português (Portugal)'), @('br', 'Português (Brasil)')
)
$porDefecto = 'en'
try {
    $cul = Get-UICulture
    switch ($cul.TwoLetterISOLanguageName) {
        { $_ -in @('es', 'gl', 'eu') } { $porDefecto = 'es' }
        'ca' { $porDefecto = 'ca' }
        'fr' { $porDefecto = 'fr' }
        'de' { $porDefecto = 'de' }
        'it' { $porDefecto = 'it' }
        'pt' { if ($cul.Name -eq 'pt-BR') { $porDefecto = 'br' } else { $porDefecto = 'pt' } }
    }
} catch {}
$nDef = 1
for ($i = 0; $i -lt $IDIOMAS.Count; $i++) { if ($IDIOMAS[$i][0] -eq $porDefecto) { $nDef = $i + 1 } }

Clear-Host
Write-Host '=================================================================' -ForegroundColor Cyan
Write-Host '   E-195 X-Crafts - Touch Portal' -ForegroundColor Cyan
Write-Host '   Idioma / Language / Langue / Sprache / Lingua' -ForegroundColor Cyan
Write-Host '=================================================================' -ForegroundColor Cyan
for ($i = 0; $i -lt $IDIOMAS.Count; $i++) { Write-Host ("      {0}) {1}" -f ($i + 1), $IDIOMAS[$i][1]) }
Write-Host ''
do {
    $n = Read-Host ("  1-8 (Intro / Enter = {0})" -f $nDef)
    if (-not $n) { $n = "$nDef" }
} until ($n -match '^[1-8]$')
$script:lang = $IDIOMAS[[int]$n - 1][0]

# Final: espera Intro con el texto en el idioma elegido (el .bat ya no hace pause)
function Salir($codigo) {
    try { Stop-Transcript | Out-Null } catch {}
    Write-Host ''
    try { Read-Host ('  ' + (T 'salir')) | Out-Null } catch {}
    exit $codigo
}

# Descarga con barra de progreso y porcentaje (Invoke-WebRequest no muestra nada)
# Barra de progreso común: [####----]  45 %  texto
function Barra($hecho, $total, $texto) {
    if ($total -le 0) { return }
    $pc = [int][math]::Floor($hecho * 100 / $total)
    if ($pc -eq $script:ultimoPc) { return }
    $script:ultimoPc = $pc
    $llenos = [int][math]::Floor($pc / 5)
    Write-Host -NoNewline ("`r      [{0}] {1,3} %  {2}" -f (('#' * $llenos) + ('-' * (20 - $llenos))), $pc, $texto)
}

# Descarga con barra (Invoke-WebRequest no muestra nada)
function Descargar($url, $archivoDestino) {
    $req = [System.Net.HttpWebRequest]::Create($url)
    $req.UserAgent = 'E195-Instalador'
    $resp = $req.GetResponse()
    $total = $resp.ContentLength
    $entrada = $resp.GetResponseStream()
    $salida = [System.IO.File]::Create($archivoDestino)
    $script:ultimoPc = -1
    try {
        $buf = New-Object byte[] 65536
        $leido = 0; $ultimoMb = -1
        while (($cuantos = $entrada.Read($buf, 0, $buf.Length)) -gt 0) {
            $salida.Write($buf, 0, $cuantos); $leido += $cuantos
            if ($total -gt 0) {
                Barra $leido $total ("({0:N1} / {1:N1} MB)" -f ($leido / 1MB), ($total / 1MB))
            } else {
                $mb = [int][math]::Floor($leido / 1MB)
                if ($mb -ne $ultimoMb) { $ultimoMb = $mb; Write-Host -NoNewline ("`r      {0:N1} MB" -f ($leido / 1MB)) }
            }
        }
        Write-Host ''
    } finally {
        $salida.Close(); $entrada.Close(); $resp.Close()
    }
}

# Descomprime un zip archivo a archivo, con barra
function Descomprimir($archivoZip, $carpeta) {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $base = [System.IO.Path]::GetFullPath($carpeta).TrimEnd('\') + '\'
    $z = [System.IO.Compression.ZipFile]::OpenRead($archivoZip)
    $script:ultimoPc = -1
    try {
        $entradas = @($z.Entries); $hechas = 0
        foreach ($e in $entradas) {
            $hechas++
            $ruta = [System.IO.Path]::GetFullPath((Join-Path $carpeta ($e.FullName -replace '/', '\')))
            if ($ruta.StartsWith($base, [System.StringComparison]::OrdinalIgnoreCase)) {
                if ($e.FullName.EndsWith('/')) {
                    New-Item -ItemType Directory -Force -Path $ruta | Out-Null
                } else {
                    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $ruta) | Out-Null
                    [System.IO.Compression.ZipFileExtensions]::ExtractToFile($e, $ruta, $true)
                }
            }
            Barra $hechas $entradas.Count ("({0} / {1})" -f $hechas, $entradas.Count)
        }
        Write-Host ''
    } finally {
        $z.Dispose()
    }
}

# Copia una carpeta entera archivo a archivo, con barra
function Copiar-Carpeta($origen, $destino) {
    $origen = [System.IO.Path]::GetFullPath($origen).TrimEnd('\')
    $archivos = @(Get-ChildItem -LiteralPath $origen -Recurse -File)
    $script:ultimoPc = -1; $hechos = 0
    foreach ($a in $archivos) {
        $hechos++
        $rel = $a.FullName.Substring($origen.Length).TrimStart('\')
        $d = Join-Path $destino $rel
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $d) | Out-Null
        Copy-Item -LiteralPath $a.FullName -Destination $d -Force
        Barra $hechos $archivos.Count ("({0} / {1})" -f $hechos, $archivos.Count)
    }
    Write-Host ''
}

function Titulo($t) { Write-Host ''; Write-Host "== $t ==" -ForegroundColor Cyan }
function Bien($t)   { Write-Host "  OK  $t" -ForegroundColor Green }
function Aviso($t)  { Write-Host "  !!  $t" -ForegroundColor Yellow; [void]$avisos.Add($t) }
function Info($t)   { Write-Host "      $t" }

function Esperar-Cierre($nombres, $programa, $como) {
    while ($true) {
        $p = Get-Process -ErrorAction SilentlyContinue | Where-Object { $nombres -contains $_.ProcessName }
        if (-not $p) { return }
        Write-Host ''
        Write-Host ('  ' + ((T 'abierto') -f $programa)) -ForegroundColor Yellow
        if ($como) { Info $como }
        Write-Host ''
        Read-Host ('  ' + (T 'pausa_cerrado')) | Out-Null
    }
}

function Copia-Seguridad($archivo, $sub) {
    if (Test-Path -LiteralPath $archivo) {
        $dest = Join-Path $script:copias $sub
        New-Item -ItemType Directory -Force -Path $dest | Out-Null
        Copy-Item -LiteralPath $archivo -Destination $dest -Force
    }
}

function Iguales($a, $b) {
    if (-not (Test-Path -LiteralPath $b)) { return $false }
    return (Get-FileHash -LiteralPath $a).Hash -eq (Get-FileHash -LiteralPath $b).Hash
}

Clear-Host
Write-Host '=================================================================' -ForegroundColor Cyan
Write-Host ('   ' + ((T 'titulo') -f $VERSION)) -ForegroundColor Cyan
Write-Host '=================================================================' -ForegroundColor Cyan
Info (T 'intro1')
Info (T 'intro2')
Info (T 'intro3')
Info (T 'intro4')

# ------------------------------------------------------------------ 1. X-Plane 12
Titulo (T 's1')
$candidatos = @()
$archivoXp = Join-Path $env:LOCALAPPDATA 'x-plane_install_12.txt'
if (Test-Path -LiteralPath $archivoXp) {
    foreach ($l in Get-Content -LiteralPath $archivoXp) {
        $c = $l.Trim().Replace('/', '\').TrimEnd('\')
        if ($c -and (Test-Path -LiteralPath (Join-Path $c 'Resources\plugins'))) { $candidatos += $c }
    }
}
foreach ($c in @('C:\X-Plane 12', 'D:\X-Plane 12', 'E:\X-Plane 12', "$env:USERPROFILE\Desktop\X-Plane 12")) {
    if ((Test-Path -LiteralPath (Join-Path $c 'Resources\plugins')) -and ($candidatos -notcontains $c)) { $candidatos += $c }
}
$candidatos = @($candidatos | Select-Object -Unique)

$xp = $null
if ($candidatos.Count -eq 1) {
    $xp = $candidatos[0]
} elseif ($candidatos.Count -gt 1) {
    Info (T 'varias')
    for ($i = 0; $i -lt $candidatos.Count; $i++) { Info ("  {0}) {1}" -f ($i + 1), $candidatos[$i]) }
    do { $n = Read-Host ('  ' + (T 'numero')) } until ($n -match '^\d+$' -and [int]$n -ge 1 -and [int]$n -le $candidatos.Count)
    $xp = $candidatos[[int]$n - 1]
}
if (-not $xp) {
    Info (T 'no_xp')
    Add-Type -AssemblyName System.Windows.Forms
    $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
    $dlg.Description = (T 'dlg')
    if ($dlg.ShowDialog() -eq 'OK' -and (Test-Path -LiteralPath (Join-Path $dlg.SelectedPath 'Resources\plugins'))) {
        $xp = $dlg.SelectedPath
    }
}
if (-not $xp) {
    Aviso (T 'xp_invalido')
} else {
    Bien ((T 'xp_ok') -f $xp)
}

$tp = Join-Path $env:APPDATA 'TouchPortal'
$script:copias = Join-Path $tp "E195_copias_seguridad\$fecha"
if (-not (Test-Path -LiteralPath $tp)) { $script:copias = Join-Path $raiz "copias_seguridad\$fecha" }

if ($xp) {
    Esperar-Cierre @('X-Plane') 'X-Plane' (T 'xp_sal')

    # -------------------------------------------------------------- 2. XPPython3
    Titulo (T 's2')
    $plugins = Join-Path $xp 'Resources\plugins'
    $xpl = Join-Path $plugins 'XPPython3\win_x64\XPPython3.xpl'
    if (Test-Path -LiteralPath $xpl) {
        Bien (T 'xp3_ya')
    } else {
        Info (T 'xp3_desc')
        $tmp = Join-Path $env:TEMP "E195_xp3_$fecha"
        try {
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            New-Item -ItemType Directory -Force -Path $tmp | Out-Null
            $zip = Join-Path $tmp 'xp3-win32.zip'
            Descargar $URL_XPPYTHON3 $zip
            Info (T 'xp3_descomp')
            Descomprimir $zip (Join-Path $tmp 'x')
            $f = Get-ChildItem -LiteralPath (Join-Path $tmp 'x') -Recurse -Filter 'XPPython3.xpl' | Where-Object { $_.Directory.Name -eq 'win_x64' } | Select-Object -First 1
            if (-not $f) { throw (T 'xp3_sinxpl') }
            $origen = $f.Directory.Parent.FullName
            $destino = Join-Path $plugins 'XPPython3'
            New-Item -ItemType Directory -Force -Path $destino | Out-Null
            Info (T 'xp3_inst')
            Copiar-Carpeta $origen $destino
            if (Test-Path -LiteralPath $xpl) { Bien (T 'xp3_ok') } else { throw (T 'xp3_nocopia') }
        } catch {
            Aviso ((T 'xp3_fallo') -f $_.Exception.Message)
            Aviso (T 'xp3_mano')
        } finally {
            Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
        }
    }

    # -------------------------------------------------------------- 3. Script
    Titulo (T 's3')
    $pp = Join-Path $plugins 'PythonPlugins'
    New-Item -ItemType Directory -Force -Path $pp | Out-Null
    # Scripts sueltos de versiones antiguas: impiden arrancar al script único
    $sueltos = Get-ChildItem -LiteralPath $pp -Filter 'PI_TP_E195_*.py' -File -ErrorAction SilentlyContinue
    if ($sueltos) {
        $viejos = Join-Path $pp 'E195_scripts_sueltos_antiguos'
        New-Item -ItemType Directory -Force -Path $viejos | Out-Null
        foreach ($s in $sueltos) { Move-Item -LiteralPath $s.FullName -Destination (Join-Path $viejos ($s.Name + '.txt')) -Force }
        Info ((T 'sueltos') -f @($sueltos).Count)
    }
    $nuevo = Join-Path $arch 'xplane\PI_TP_E195.py'
    $dest = Join-Path $pp 'PI_TP_E195.py'
    if (Iguales $nuevo $dest) {
        Bien (T 'script_aldia')
    } else {
        Copia-Seguridad $dest 'PythonPlugins'
        Copy-Item -LiteralPath $nuevo -Destination $dest -Force
        Bien (T 'script_ok')
    }
}

# ------------------------------------------------------------------ 4. Touch Portal
Titulo (T 's4')
if (-not (Test-Path -LiteralPath $tp)) {
    Aviso (T 'tp_no1')
    Aviso (T 'tp_no2')
} else {
    Esperar-Cierre @('TouchPortal', 'TouchPortalServices', $PLUGIN) 'Touch Portal' (T 'tp_cerrar')

    # Plugin
    $origenP = Join-Path $arch "touchportal\plugins\$PLUGIN"
    $destP = Join-Path $tp "plugins\$PLUGIN"
    New-Item -ItemType Directory -Force -Path $destP | Out-Null
    foreach ($f in Get-ChildItem -LiteralPath $origenP -File) {
        $d = Join-Path $destP $f.Name
        if (-not (Iguales $f.FullName $d)) {
            Copia-Seguridad $d 'plugin'
            Copy-Item -LiteralPath $f.FullName -Destination $d -Force
        }
    }
    Bien ((T 'plugin_ok') -f $PLUGIN)

    # Iconos de las páginas
    $destI = Join-Path $tp 'icons'
    New-Item -ItemType Directory -Force -Path $destI | Out-Null
    $nuevos = 0; $conflictos = 0
    foreach ($f in Get-ChildItem -LiteralPath (Join-Path $arch 'touchportal\icons') -File) {
        $d = Join-Path $destI $f.Name
        if (-not (Test-Path -LiteralPath $d)) {
            Copy-Item -LiteralPath $f.FullName -Destination $d; $nuevos++
        } elseif (-not (Iguales $f.FullName $d)) {
            if ($f.Name -like 'TP_E195_*') { Copy-Item -LiteralPath $f.FullName -Destination $d -Force; $nuevos++ }
            else { $conflictos++ }
        }
    }
    Bien ((T 'iconos_ok') -f $nuevos)
    if ($conflictos) { Aviso ((T 'iconos_conf') -f $conflictos) }

    # Paquete de iconos (para el editor de Touch Portal)
    $destPack = Join-Path $tp 'iconpacks\Icons E195'
    New-Item -ItemType Directory -Force -Path $destPack | Out-Null
    $tmpZip = Join-Path $env:TEMP "E195_iconos_$fecha.zip"
    Copy-Item -LiteralPath (Join-Path $arch 'touchportal\Icons E195.tpi') -Destination $tmpZip -Force
    Expand-Archive -LiteralPath $tmpZip -DestinationPath $destPack -Force
    Remove-Item -LiteralPath $tmpZip -Force -ErrorAction SilentlyContinue
    Bien (T 'pack_ok')

    # Páginas: la carpeta del E-195 y la página «Menu X-Plane» (en su propia carpeta: si estuviera
    # en «Xplane E195», el plugin la tomaría por una página del avión)
    foreach ($carp in Get-ChildItem -LiteralPath (Join-Path $arch 'touchportal\pages') -Directory) {
        $destPg = Join-Path $tp ("pages\" + $carp.Name)
        New-Item -ItemType Directory -Force -Path $destPg | Out-Null
        foreach ($f in Get-ChildItem -LiteralPath $carp.FullName -File) {
            $d = Join-Path $destPg $f.Name
            if (-not (Iguales $f.FullName $d)) {
                Copia-Seguridad $d 'paginas'
                Copy-Item -LiteralPath $f.FullName -Destination $d -Force
            }
            Info "  $($f.BaseName)"
        }
        Bien ((T 'paginas_ok') -f $carp.Name)
    }
}

# ------------------------------------------------------------------ Final
Titulo (T 'fin')
if (Test-Path -LiteralPath $script:copias) { Info ((T 'copia') -f $script:copias) }
if ($avisos.Count) {
    Write-Host ''
    Write-Host ('  ' + (T 'avisos')) -ForegroundColor Yellow
    foreach ($a in $avisos) { Write-Host "   - $a" -ForegroundColor Yellow }
}
Write-Host ''
Info (T 'pasos')
Info (T 'paso1')
Info (T 'paso2')
Info (T 'paso3')
Info (T 'paso3b')
Info (T 'paso4')
Info (T 'paso5')
Salir 0
