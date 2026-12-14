# Desinstalador de las páginas de Touch Portal del E-195 X-Crafts (X-Plane 12)
# Versión 1.8. Lo lanza Desinstalar_E195.bat. Habla 8 idiomas: pregunta cuál al empezar.
# No borra nada sin copia: todo lo que quita lo mueve a
# %APPDATA%\TouchPortal\E195_copias_seguridad\desinstalado_<fecha>

$ErrorActionPreference = 'Stop'
$script:lang = 'es'
trap {
    Write-Host ''
    Write-Host ('  ' + ((T 'err_title') -f $_.Exception.Message)) -ForegroundColor Red
    Write-Host ('  ' + (T 'd_err_fin')) -ForegroundColor Red
    try { Stop-Transcript | Out-Null } catch {}
    Write-Host ''
    try { Read-Host ('  ' + (T 'salir')) | Out-Null } catch {}
    exit 10
}

# ------------------------------------------------------------------ Textos (8 idiomas)
$TXT = @{
  es = @{
    err_title = "ERROR: {0}"
    abierto = "{0} está abierto. Ciérralo del todo para seguir."
    pausa_cerrado = "Cuando esté cerrado (pulsa Intro)"
    s1 = "1. Buscando X-Plane 12"
    varias = "He encontrado varias instalaciones de X-Plane 12:"
    numero = "Escribe el número de la que usas"
    no_xp = "No encuentro X-Plane 12. Elige su carpeta (la que contiene X-Plane.exe)."
    dlg = "Carpeta de X-Plane 12 (la que contiene X-Plane.exe)"
    xp_invalido = "No se ha elegido una carpeta de X-Plane 12 válida: me salto la parte de X-Plane."
    xp_ok = "X-Plane 12 en: {0}"
    xp_sal = "Sal de X-Plane antes de seguir."
    s4 = "4. Touch Portal"
    tp_cerrar = "Para cerrarlo de verdad: botón derecho en su icono junto al reloj de Windows > Exit."
    fin = "Terminado"
    avisos = "Revisa estos avisos:"
    d_err_fin = "La desinstalación no se ha completado. Envía el archivo registro_desinstalacion.txt al autor."
    d_titulo = "Desinstalador E-195 X-Crafts para Touch Portal  (v{0})"
    d_intro1 = "Este programa quita:"
    d_intro2 = "  - de X-Plane 12: el script PI_TP_E195.py (y XPPython3 solo si tú lo pides)"
    d_intro3 = "  - de Touch Portal: el plugin del E-195, sus 6 páginas, la página «Menu X-Plane», sus iconos y el paquete «Icons E195»"
    d_intro4 = "No borra nada del todo: lo guarda en una copia de seguridad por si lo quieres recuperar."
    d_pregunta = "¿Quieres desinstalar el E-195?"
    d_nada = "No he cambiado nada."
    d_s2 = "2. Script PI_TP_E195.py"
    d_script_ok = "Script quitado de Resources\plugins\PythonPlugins."
    d_script_no = "El script no estaba instalado."
    d_s3 = "3. XPPython3"
    d_xp3_no = "XPPython3 no está instalado."
    d_xp3_otros = "XPPython3 lo pueden usar otros complementos de X-Plane, no solo el E-195."
    d_xp3_n = "En PythonPlugins hay {0} script(s) de otros complementos que lo necesitan."
    d_xp3_preg = "¿Quieres quitar también XPPython3?"
    d_xp3_ok = "XPPython3 quitado."
    d_xp3_queda = "XPPython3 se queda instalado."
    d_tp_nada = "Touch Portal no está instalado en este PC: no hay nada que quitar."
    d_plugin_ok = "Plugin {0} quitado."
    d_plugin_no = "El plugin no estaba instalado."
    d_pag_ok = "Páginas de la carpeta «{0}» quitadas."
    d_pag_no = "Las páginas no estaban instaladas."
    d_pack_ok = "Paquete de iconos «Icons E195» quitado."
    d_pack_no = "El paquete de iconos no estaba instalado."
    d_iconos = "Iconos del E-195 quitados: {0}."
    d_guardado = "Lo que he quitado está guardado en: {0}"
    d_borrar = "Si no lo necesitas, puedes borrar esa carpeta."
    sn = "(S/N)"
    salir = "Pulsa Intro para cerrar esta ventana"
  }
  ca = @{
    err_title = "ERROR: {0}"
    abierto = "{0} és obert. Tanca'l del tot per continuar."
    pausa_cerrado = "Quan estigui tancat (prem Retorn)"
    s1 = "1. Buscant X-Plane 12"
    varias = "He trobat diverses instal·lacions d'X-Plane 12:"
    numero = "Escriu el número de la que fas servir"
    no_xp = "No trobo X-Plane 12. Tria la seva carpeta (la que conté X-Plane.exe)."
    dlg = "Carpeta d'X-Plane 12 (la que conté X-Plane.exe)"
    xp_invalido = "No s'ha triat una carpeta d'X-Plane 12 vàlida: em salto la part d'X-Plane."
    xp_ok = "X-Plane 12 a: {0}"
    xp_sal = "Surt d'X-Plane abans de continuar."
    s4 = "4. Touch Portal"
    tp_cerrar = "Per tancar-lo de debò: botó dret a la seva icona al costat del rellotge de Windows > Exit."
    fin = "Acabat"
    avisos = "Revisa aquests avisos:"
    d_err_fin = "La desinstal·lació no s'ha completat. Envia el fitxer registro_desinstalacion.txt a l'autor."
    d_titulo = "Desinstal·lador E-195 X-Crafts per a Touch Portal  (v{0})"
    d_intro1 = "Aquest programa treu:"
    d_intro2 = "  - d'X-Plane 12: l'script PI_TP_E195.py (i XPPython3 només si tu ho demanes)"
    d_intro3 = "  - de Touch Portal: el plugin de l'E-195, les seves 6 pàgines, la pàgina «Menu X-Plane», les icones i el paquet «Icons E195»"
    d_intro4 = "No esborra res del tot: ho desa en una còpia de seguretat per si ho vols recuperar."
    d_pregunta = "Vols desinstal·lar l'E-195?"
    d_nada = "No he canviat res."
    d_s2 = "2. Script PI_TP_E195.py"
    d_script_ok = "Script tret de Resources\plugins\PythonPlugins."
    d_script_no = "L'script no estava instal·lat."
    d_s3 = "3. XPPython3"
    d_xp3_no = "XPPython3 no està instal·lat."
    d_xp3_otros = "XPPython3 el poden fer servir altres complements d'X-Plane, no només l'E-195."
    d_xp3_n = "A PythonPlugins hi ha {0} script(s) d'altres complements que el necessiten."
    d_xp3_preg = "Vols treure també XPPython3?"
    d_xp3_ok = "XPPython3 tret."
    d_xp3_queda = "XPPython3 es queda instal·lat."
    d_tp_nada = "Touch Portal no està instal·lat en aquest PC: no hi ha res a treure."
    d_plugin_ok = "Plugin {0} tret."
    d_plugin_no = "El plugin no estava instal·lat."
    d_pag_ok = "Pàgines de la carpeta «{0}» tretes."
    d_pag_no = "Les pàgines no estaven instal·lades."
    d_pack_ok = "Paquet d'icones «Icons E195» tret."
    d_pack_no = "El paquet d'icones no estava instal·lat."
    d_iconos = "Icones de l'E-195 tretes: {0}."
    d_guardado = "El que he tret està desat a: {0}"
    d_borrar = "Si no ho necessites, pots esborrar aquesta carpeta."
    sn = "(S/N)"
    salir = "Prem Retorn per tancar aquesta finestra"
  }
  fr = @{
    err_title = "ERREUR : {0}"
    abierto = "{0} est ouvert. Fermez-le complètement pour continuer."
    pausa_cerrado = "Quand il est fermé (appuyez sur Entrée)"
    s1 = "1. Recherche de X-Plane 12"
    varias = "J'ai trouvé plusieurs installations de X-Plane 12 :"
    numero = "Tapez le numéro de celle que vous utilisez"
    no_xp = "Je ne trouve pas X-Plane 12. Choisissez son dossier (celui qui contient X-Plane.exe)."
    dlg = "Dossier de X-Plane 12 (celui qui contient X-Plane.exe)"
    xp_invalido = "Aucun dossier X-Plane 12 valide choisi : je saute la partie X-Plane."
    xp_ok = "X-Plane 12 dans : {0}"
    xp_sal = "Quittez X-Plane avant de continuer."
    s4 = "4. Touch Portal"
    tp_cerrar = "Pour le fermer vraiment : clic droit sur son icône près de l'horloge de Windows > Exit."
    fin = "Terminé"
    avisos = "Vérifiez ces avertissements :"
    d_err_fin = "La désinstallation n'est pas terminée. Envoyez le fichier registro_desinstalacion.txt à l'auteur."
    d_titulo = "Désinstallateur E-195 X-Crafts pour Touch Portal  (v{0})"
    d_intro1 = "Ce programme retire :"
    d_intro2 = "  - de X-Plane 12 : le script PI_TP_E195.py (et XPPython3 seulement si vous le demandez)"
    d_intro3 = "  - de Touch Portal : le plugin de l'E-195, ses 6 pages, la page « Menu X-Plane », ses icônes et le pack « Icons E195 »"
    d_intro4 = "Rien n'est effacé définitivement : tout est gardé dans une sauvegarde au cas où vous voudriez le récupérer."
    d_pregunta = "Voulez-vous désinstaller l'E-195 ?"
    d_nada = "Je n'ai rien modifié."
    d_s2 = "2. Script PI_TP_E195.py"
    d_script_ok = "Script retiré de Resources\plugins\PythonPlugins."
    d_script_no = "Le script n'était pas installé."
    d_s3 = "3. XPPython3"
    d_xp3_no = "XPPython3 n'est pas installé."
    d_xp3_otros = "XPPython3 peut servir à d'autres modules de X-Plane, pas seulement à l'E-195."
    d_xp3_n = "Dans PythonPlugins, {0} script(s) d'autres modules en ont besoin."
    d_xp3_preg = "Voulez-vous aussi retirer XPPython3 ?"
    d_xp3_ok = "XPPython3 retiré."
    d_xp3_queda = "XPPython3 reste installé."
    d_tp_nada = "Touch Portal n'est pas installé sur ce PC : rien à retirer."
    d_plugin_ok = "Plugin {0} retiré."
    d_plugin_no = "Le plugin n'était pas installé."
    d_pag_ok = "Pages du dossier « {0} » retirées."
    d_pag_no = "Les pages n'étaient pas installées."
    d_pack_ok = "Pack d'icônes « Icons E195 » retiré."
    d_pack_no = "Le pack d'icônes n'était pas installé."
    d_iconos = "Icônes de l'E-195 retirées : {0}."
    d_guardado = "Ce que j'ai retiré est gardé dans : {0}"
    d_borrar = "Si vous n'en avez pas besoin, vous pouvez supprimer ce dossier."
    sn = "(O/N)"
    salir = "Appuyez sur Entrée pour fermer cette fenêtre"
  }
  en = @{
    err_title = "ERROR: {0}"
    abierto = "{0} is open. Close it completely to continue."
    pausa_cerrado = "When it is closed (press Enter)"
    s1 = "1. Looking for X-Plane 12"
    varias = "I found several X-Plane 12 installations:"
    numero = "Type the number of the one you use"
    no_xp = "I cannot find X-Plane 12. Choose its folder (the one that contains X-Plane.exe)."
    dlg = "X-Plane 12 folder (the one that contains X-Plane.exe)"
    xp_invalido = "No valid X-Plane 12 folder was chosen: skipping the X-Plane part."
    xp_ok = "X-Plane 12 in: {0}"
    xp_sal = "Quit X-Plane before continuing."
    s4 = "4. Touch Portal"
    tp_cerrar = "To really close it: right-click its icon next to the Windows clock > Exit."
    fin = "Finished"
    avisos = "Check these warnings:"
    d_err_fin = "The uninstallation did not finish. Send the file registro_desinstalacion.txt to the author."
    d_titulo = "E-195 X-Crafts Uninstaller for Touch Portal  (v{0})"
    d_intro1 = "This program removes:"
    d_intro2 = "  - from X-Plane 12: the script PI_TP_E195.py (and XPPython3 only if you ask for it)"
    d_intro3 = "  - from Touch Portal: the E-195 plugin, its 6 pages, the «Menu X-Plane» page, its icons and the «Icons E195» pack"
    d_intro4 = "Nothing is deleted for good: it is kept in a backup in case you want it back."
    d_pregunta = "Do you want to uninstall the E-195?"
    d_nada = "I have not changed anything."
    d_s2 = "2. Script PI_TP_E195.py"
    d_script_ok = "Script removed from Resources\plugins\PythonPlugins."
    d_script_no = "The script was not installed."
    d_s3 = "3. XPPython3"
    d_xp3_no = "XPPython3 is not installed."
    d_xp3_otros = "Other X-Plane add-ons may use XPPython3, not only the E-195."
    d_xp3_n = "PythonPlugins has {0} script(s) from other add-ons that need it."
    d_xp3_preg = "Do you also want to remove XPPython3?"
    d_xp3_ok = "XPPython3 removed."
    d_xp3_queda = "XPPython3 stays installed."
    d_tp_nada = "Touch Portal is not installed on this PC: nothing to remove."
    d_plugin_ok = "Plugin {0} removed."
    d_plugin_no = "The plugin was not installed."
    d_pag_ok = "Pages in the «{0}» folder removed."
    d_pag_no = "The pages were not installed."
    d_pack_ok = "Icon pack «Icons E195» removed."
    d_pack_no = "The icon pack was not installed."
    d_iconos = "E-195 icons removed: {0}."
    d_guardado = "What I removed is kept in: {0}"
    d_borrar = "If you don't need it, you can delete that folder."
    sn = "(Y/N)"
    salir = "Press Enter to close this window"
  }
  de = @{
    err_title = "FEHLER: {0}"
    abierto = "{0} ist geöffnet. Schließen Sie es vollständig, um fortzufahren."
    pausa_cerrado = "Wenn es geschlossen ist (Eingabetaste drücken)"
    s1 = "1. X-Plane 12 wird gesucht"
    varias = "Ich habe mehrere X-Plane-12-Installationen gefunden:"
    numero = "Geben Sie die Nummer der verwendeten ein"
    no_xp = "Ich finde X-Plane 12 nicht. Wählen Sie seinen Ordner (den mit X-Plane.exe)."
    dlg = "X-Plane-12-Ordner (der mit X-Plane.exe)"
    xp_invalido = "Kein gültiger X-Plane-12-Ordner gewählt: der X-Plane-Teil wird übersprungen."
    xp_ok = "X-Plane 12 in: {0}"
    xp_sal = "Beenden Sie X-Plane, bevor Sie fortfahren."
    s4 = "4. Touch Portal"
    tp_cerrar = "Zum wirklichen Schließen: Rechtsklick auf das Symbol neben der Windows-Uhr > Exit."
    fin = "Fertig"
    avisos = "Prüfen Sie diese Warnungen:"
    d_err_fin = "Die Deinstallation wurde nicht abgeschlossen. Senden Sie die Datei registro_desinstalacion.txt an den Autor."
    d_titulo = "E-195 X-Crafts Deinstallationsprogramm für Touch Portal  (v{0})"
    d_intro1 = "Dieses Programm entfernt:"
    d_intro2 = "  - aus X-Plane 12: das Skript PI_TP_E195.py (und XPPython3 nur, wenn Sie es wünschen)"
    d_intro3 = "  - aus Touch Portal: das E-195-Plugin, seine 6 Seiten, die Seite »Menu X-Plane«, seine Symbole und das Paket »Icons E195«"
    d_intro4 = "Nichts wird endgültig gelöscht: alles kommt in eine Sicherung, falls Sie es zurückhaben möchten."
    d_pregunta = "Möchten Sie die E-195 deinstallieren?"
    d_nada = "Ich habe nichts geändert."
    d_s2 = "2. Skript PI_TP_E195.py"
    d_script_ok = "Skript aus Resources\plugins\PythonPlugins entfernt."
    d_script_no = "Das Skript war nicht installiert."
    d_s3 = "3. XPPython3"
    d_xp3_no = "XPPython3 ist nicht installiert."
    d_xp3_otros = "XPPython3 kann auch von anderen X-Plane-Erweiterungen genutzt werden, nicht nur von der E-195."
    d_xp3_n = "In PythonPlugins gibt es {0} Skript(e) anderer Erweiterungen, die es brauchen."
    d_xp3_preg = "Möchten Sie auch XPPython3 entfernen?"
    d_xp3_ok = "XPPython3 entfernt."
    d_xp3_queda = "XPPython3 bleibt installiert."
    d_tp_nada = "Touch Portal ist auf diesem PC nicht installiert: nichts zu entfernen."
    d_plugin_ok = "Plugin {0} entfernt."
    d_plugin_no = "Das Plugin war nicht installiert."
    d_pag_ok = "Seiten im Ordner »{0}« entfernt."
    d_pag_no = "Die Seiten waren nicht installiert."
    d_pack_ok = "Symbolpaket »Icons E195« entfernt."
    d_pack_no = "Das Symbolpaket war nicht installiert."
    d_iconos = "E-195-Symbole entfernt: {0}."
    d_guardado = "Was ich entfernt habe, liegt in: {0}"
    d_borrar = "Wenn Sie es nicht brauchen, können Sie diesen Ordner löschen."
    sn = "(J/N)"
    salir = "Drücken Sie die Eingabetaste, um dieses Fenster zu schließen"
  }
  it = @{
    err_title = "ERRORE: {0}"
    abierto = "{0} è aperto. Chiudilo del tutto per continuare."
    pausa_cerrado = "Quando è chiuso (premi Invio)"
    s1 = "1. Ricerca di X-Plane 12"
    varias = "Ho trovato più installazioni di X-Plane 12:"
    numero = "Scrivi il numero di quella che usi"
    no_xp = "Non trovo X-Plane 12. Scegli la sua cartella (quella che contiene X-Plane.exe)."
    dlg = "Cartella di X-Plane 12 (quella che contiene X-Plane.exe)"
    xp_invalido = "Non è stata scelta una cartella di X-Plane 12 valida: salto la parte di X-Plane."
    xp_ok = "X-Plane 12 in: {0}"
    xp_sal = "Esci da X-Plane prima di continuare."
    s4 = "4. Touch Portal"
    tp_cerrar = "Per chiuderlo davvero: tasto destro sulla sua icona vicino all'orologio di Windows > Exit."
    fin = "Finito"
    avisos = "Controlla questi avvisi:"
    d_err_fin = "La disinstallazione non è stata completata. Invia il file registro_desinstalacion.txt all'autore."
    d_titulo = "Programma di disinstallazione E-195 X-Crafts per Touch Portal  (v{0})"
    d_intro1 = "Questo programma rimuove:"
    d_intro2 = "  - da X-Plane 12: lo script PI_TP_E195.py (e XPPython3 solo se lo chiedi tu)"
    d_intro3 = "  - da Touch Portal: il plugin dell'E-195, le sue 6 pagine, la pagina «Menu X-Plane», le icone e il pacchetto «Icons E195»"
    d_intro4 = "Non cancella nulla del tutto: lo conserva in una copia di sicurezza nel caso tu voglia recuperarlo."
    d_pregunta = "Vuoi disinstallare l'E-195?"
    d_nada = "Non ho cambiato nulla."
    d_s2 = "2. Script PI_TP_E195.py"
    d_script_ok = "Script rimosso da Resources\plugins\PythonPlugins."
    d_script_no = "Lo script non era installato."
    d_s3 = "3. XPPython3"
    d_xp3_no = "XPPython3 non è installato."
    d_xp3_otros = "XPPython3 può essere usato da altri componenti aggiuntivi di X-Plane, non solo dall'E-195."
    d_xp3_n = "In PythonPlugins ci sono {0} script di altri componenti che ne hanno bisogno."
    d_xp3_preg = "Vuoi rimuovere anche XPPython3?"
    d_xp3_ok = "XPPython3 rimosso."
    d_xp3_queda = "XPPython3 resta installato."
    d_tp_nada = "Touch Portal non è installato su questo PC: non c'è nulla da rimuovere."
    d_plugin_ok = "Plugin {0} rimosso."
    d_plugin_no = "Il plugin non era installato."
    d_pag_ok = "Pagine della cartella «{0}» rimosse."
    d_pag_no = "Le pagine non erano installate."
    d_pack_ok = "Pacchetto di icone «Icons E195» rimosso."
    d_pack_no = "Il pacchetto di icone non era installato."
    d_iconos = "Icone dell'E-195 rimosse: {0}."
    d_guardado = "Quello che ho rimosso è conservato in: {0}"
    d_borrar = "Se non ti serve, puoi cancellare quella cartella."
    sn = "(S/N)"
    salir = "Premi Invio per chiudere questa finestra"
  }
  pt = @{
    err_title = "ERRO: {0}"
    abierto = "{0} está aberto. Feche-o por completo para continuar."
    pausa_cerrado = "Quando estiver fechado (prima Enter)"
    s1 = "1. A procurar o X-Plane 12"
    varias = "Encontrei várias instalações do X-Plane 12:"
    numero = "Escreva o número da que usa"
    no_xp = "Não encontro o X-Plane 12. Escolha a sua pasta (a que contém X-Plane.exe)."
    dlg = "Pasta do X-Plane 12 (a que contém X-Plane.exe)"
    xp_invalido = "Não foi escolhida uma pasta do X-Plane 12 válida: salto a parte do X-Plane."
    xp_ok = "X-Plane 12 em: {0}"
    xp_sal = "Saia do X-Plane antes de continuar."
    s4 = "4. Touch Portal"
    tp_cerrar = "Para o fechar mesmo: botão direito no ícone junto ao relógio do Windows > Exit."
    fin = "Concluído"
    avisos = "Reveja estes avisos:"
    d_err_fin = "A desinstalação não foi concluída. Envie o ficheiro registro_desinstalacion.txt ao autor."
    d_titulo = "Desinstalador E-195 X-Crafts para Touch Portal  (v{0})"
    d_intro1 = "Este programa remove:"
    d_intro2 = "  - do X-Plane 12: o script PI_TP_E195.py (e o XPPython3 só se o pedir)"
    d_intro3 = "  - do Touch Portal: o plugin do E-195, as suas 6 páginas, a página «Menu X-Plane», os ícones e o pacote «Icons E195»"
    d_intro4 = "Não apaga nada de vez: guarda tudo numa cópia de segurança, caso o queira recuperar."
    d_pregunta = "Quer desinstalar o E-195?"
    d_nada = "Não alterei nada."
    d_s2 = "2. Script PI_TP_E195.py"
    d_script_ok = "Script removido de Resources\plugins\PythonPlugins."
    d_script_no = "O script não estava instalado."
    d_s3 = "3. XPPython3"
    d_xp3_no = "O XPPython3 não está instalado."
    d_xp3_otros = "O XPPython3 pode ser usado por outros complementos do X-Plane, não só pelo E-195."
    d_xp3_n = "Em PythonPlugins há {0} script(s) de outros complementos que precisam dele."
    d_xp3_preg = "Quer remover também o XPPython3?"
    d_xp3_ok = "XPPython3 removido."
    d_xp3_queda = "O XPPython3 fica instalado."
    d_tp_nada = "O Touch Portal não está instalado neste PC: não há nada a remover."
    d_plugin_ok = "Plugin {0} removido."
    d_plugin_no = "O plugin não estava instalado."
    d_pag_ok = "Páginas da pasta «{0}» removidas."
    d_pag_no = "As páginas não estavam instaladas."
    d_pack_ok = "Pacote de ícones «Icons E195» removido."
    d_pack_no = "O pacote de ícones não estava instalado."
    d_iconos = "Ícones do E-195 removidos: {0}."
    d_guardado = "O que removi está guardado em: {0}"
    d_borrar = "Se não precisar, pode apagar essa pasta."
    sn = "(S/N)"
    salir = "Prima Enter para fechar esta janela"
  }
  br = @{
    err_title = "ERRO: {0}"
    abierto = "{0} está aberto. Feche-o por completo para continuar."
    pausa_cerrado = "Quando estiver fechado (pressione Enter)"
    s1 = "1. Procurando o X-Plane 12"
    varias = "Encontrei várias instalações do X-Plane 12:"
    numero = "Digite o número da que você usa"
    no_xp = "Não encontro o X-Plane 12. Escolha a pasta dele (a que contém X-Plane.exe)."
    dlg = "Pasta do X-Plane 12 (a que contém X-Plane.exe)"
    xp_invalido = "Nenhuma pasta válida do X-Plane 12 foi escolhida: pulo a parte do X-Plane."
    xp_ok = "X-Plane 12 em: {0}"
    xp_sal = "Saia do X-Plane antes de continuar."
    s4 = "4. Touch Portal"
    tp_cerrar = "Para fechar de verdade: botão direito no ícone ao lado do relógio do Windows > Exit."
    fin = "Concluído"
    avisos = "Revise estes avisos:"
    d_err_fin = "A desinstalação não foi concluída. Envie o arquivo registro_desinstalacion.txt ao autor."
    d_titulo = "Desinstalador E-195 X-Crafts para Touch Portal  (v{0})"
    d_intro1 = "Este programa remove:"
    d_intro2 = "  - do X-Plane 12: o script PI_TP_E195.py (e o XPPython3 só se você pedir)"
    d_intro3 = "  - do Touch Portal: o plugin do E-195, suas 6 páginas, a página «Menu X-Plane», seus ícones e o pacote «Icons E195»"
    d_intro4 = "Não apaga nada de vez: guarda tudo em um backup, caso você queira recuperar."
    d_pregunta = "Você quer desinstalar o E-195?"
    d_nada = "Não alterei nada."
    d_s2 = "2. Script PI_TP_E195.py"
    d_script_ok = "Script removido de Resources\plugins\PythonPlugins."
    d_script_no = "O script não estava instalado."
    d_s3 = "3. XPPython3"
    d_xp3_no = "O XPPython3 não está instalado."
    d_xp3_otros = "O XPPython3 pode ser usado por outros complementos do X-Plane, não só pelo E-195."
    d_xp3_n = "Em PythonPlugins há {0} script(s) de outros complementos que precisam dele."
    d_xp3_preg = "Você quer remover também o XPPython3?"
    d_xp3_ok = "XPPython3 removido."
    d_xp3_queda = "O XPPython3 continua instalado."
    d_tp_nada = "O Touch Portal não está instalado neste PC: não há nada para remover."
    d_plugin_ok = "Plugin {0} removido."
    d_plugin_no = "O plugin não estava instalado."
    d_pag_ok = "Páginas da pasta «{0}» removidas."
    d_pag_no = "As páginas não estavam instaladas."
    d_pack_ok = "Pacote de ícones «Icons E195» removido."
    d_pack_no = "O pacote de ícones não estava instalado."
    d_iconos = "Ícones do E-195 removidos: {0}."
    d_guardado = "O que removi está guardado em: {0}"
    d_borrar = "Se não precisar, você pode apagar essa pasta."
    sn = "(S/N)"
    salir = "Pressione Enter para fechar esta janela"
  }
}

function T($k) {
    $v = $TXT[$script:lang][$k]
    if ($null -eq $v) { $v = $TXT['en'][$k] }
    return $v
}

$ProgressPreference = 'SilentlyContinue'
$VERSION = '1.8'
$PLUGIN = 'Plugin-TP-UDP-Xplane-E195-X-Crafts'
$PAGINAS = 'Xplane E195'

$raiz = Split-Path -Parent $PSScriptRoot      # carpeta del instalador
$fecha = Get-Date -Format 'yyyyMMdd_HHmmss'
$avisos = New-Object System.Collections.ArrayList

try { Start-Transcript -Path (Join-Path $raiz 'registro_desinstalacion.txt') -Force | Out-Null } catch {}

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

# Mueve un archivo o carpeta a la copia de seguridad (no se pierde nada)
function Quitar($ruta, $sub) {
    if (-not (Test-Path -LiteralPath $ruta)) { return $false }
    $dest = Join-Path $script:copias $sub
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    $final = Join-Path $dest (Split-Path -Leaf $ruta)
    if (Test-Path -LiteralPath $final) { Remove-Item -LiteralPath $final -Recurse -Force }
    Move-Item -LiteralPath $ruta -Destination $dest -Force
    return $true
}

# Sí/No: vale S, Y, O o J para sí, y N para no, en cualquier idioma
function SiNo($t) {
    do { $r = ([string](Read-Host ('  ' + $t + ' ' + (T 'sn')))).Trim().ToUpper() } until ($r -match '^[SYOJN]$')
    return ($r -ne 'N')
}

Clear-Host
Write-Host '=================================================================' -ForegroundColor Cyan
Write-Host ('   ' + ((T 'd_titulo') -f $VERSION)) -ForegroundColor Cyan
Write-Host '=================================================================' -ForegroundColor Cyan
Info (T 'd_intro1')
Info (T 'd_intro2')
Info (T 'd_intro3')
Info (T 'd_intro4')
Write-Host ''
if (-not (SiNo (T 'd_pregunta'))) {
    Info (T 'd_nada')
    Salir 0
}

$tp = Join-Path $env:APPDATA 'TouchPortal'
$script:copias = Join-Path $tp "E195_copias_seguridad\desinstalado_$fecha"
if (-not (Test-Path -LiteralPath $tp)) { $script:copias = Join-Path $raiz "copias_seguridad\desinstalado_$fecha" }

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
    Esperar-Cierre @('X-Plane') 'X-Plane' (T 'xp_sal')
    $plugins = Join-Path $xp 'Resources\plugins'
    $pp = Join-Path $plugins 'PythonPlugins'

    # -------------------------------------------------------------- 2. Script
    Titulo (T 'd_s2')
    $quitado = Quitar (Join-Path $pp 'PI_TP_E195.py') 'PythonPlugins'
    [void](Quitar (Join-Path $pp 'E195_scripts_sueltos_antiguos') 'PythonPlugins')
    if ($quitado) { Bien (T 'd_script_ok') } else { Info (T 'd_script_no') }

    # -------------------------------------------------------------- 3. XPPython3
    Titulo (T 'd_s3')
    $xp3 = Join-Path $plugins 'XPPython3'
    if (-not (Test-Path -LiteralPath $xp3)) {
        Info (T 'd_xp3_no')
    } else {
        $otros = @(Get-ChildItem -LiteralPath $pp -Filter 'PI_*.py' -File -ErrorAction SilentlyContinue)
        Info (T 'd_xp3_otros')
        if ($otros.Count) { Info ((T 'd_xp3_n') -f $otros.Count) }
        if (SiNo (T 'd_xp3_preg')) {
            [void](Quitar $xp3 'XPPython3')
            Bien (T 'd_xp3_ok')
        } else {
            Info (T 'd_xp3_queda')
        }
    }
}

# ------------------------------------------------------------------ 4. Touch Portal
Titulo (T 's4')
if (-not (Test-Path -LiteralPath $tp)) {
    Info (T 'd_tp_nada')
} else {
    Esperar-Cierre @('TouchPortal', 'TouchPortalServices', $PLUGIN) 'Touch Portal' (T 'tp_cerrar')

    if (Quitar (Join-Path $tp "plugins\$PLUGIN") 'plugin') { Bien ((T 'd_plugin_ok') -f $PLUGIN) } else { Info (T 'd_plugin_no') }
    if (Quitar (Join-Path $tp "pages\$PAGINAS") 'paginas') { Bien ((T 'd_pag_ok') -f $PAGINAS) } else { Info (T 'd_pag_no') }
    $menuXP = Join-Path $tp 'pages\Menu X-Plane'
    if ((Test-Path -LiteralPath $menuXP) -and (Quitar $menuXP 'paginas')) { Bien ((T 'd_pag_ok') -f 'Menu X-Plane') }
    if (Quitar (Join-Path $tp 'iconpacks\Icons E195') 'iconpacks') { Bien (T 'd_pack_ok') } else { Info (T 'd_pack_no') }

    $n = 0
    foreach ($f in @(Get-ChildItem -LiteralPath (Join-Path $tp 'icons') -Filter 'TP_E195_*' -File -ErrorAction SilentlyContinue)) {
        [void](Quitar $f.FullName 'icons'); $n++
    }
    Bien ((T 'd_iconos') -f $n)
}

# ------------------------------------------------------------------ Final
Titulo (T 'fin')
if (Test-Path -LiteralPath $script:copias) {
    Info ((T 'd_guardado') -f $script:copias)
    Info (T 'd_borrar')
}
if ($avisos.Count) {
    Write-Host ''
    Write-Host ('  ' + (T 'avisos')) -ForegroundColor Yellow
    foreach ($a in $avisos) { Write-Host "   - $a" -ForegroundColor Yellow }
}
Salir 0
