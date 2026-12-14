# ---------------------------------- PARTE: principal ----------------------------------
# Esta parte del script carga las demás partes, activa las que están a True en ACTIVAS y, si una falla, la apunta en E195_unico_log.txt y sigue con las demás.
import os
import time
import types
import xp

VERSION = "2.8k (10-dic-2026, EFB con hora UTC y local del sim)"
ACTIVAS = {
    "arranque": True,
    "dcp": True,
    "mantener": True,
    "cdu": True,
    "toconfig": True,
    "trim": True,
    "vistas": True,
    "webcdu": True,
    "efb": True,
}
LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_unico_log.txt")

def log(texto):
    linea = time.strftime("%Y-%m-%d %H:%M:%S") + " " + texto
    print("TP E195: " + linea)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except Exception:
        pass

class PythonInterface:
    def __init__(self):
        self.Name = "TP E195 (todo en uno)"
        self.Sig = "tp.e195.unico"
        self.Desc = "Ayudantes de Touch Portal para el E-195 de X-Crafts, en un solo script."
        self.partes = {}
        self.activas = []

    def XPluginStart(self):
        for nombre, codigo in PARTES:
            if not ACTIVAS.get(nombre, False):
                continue
            try:
                m = types.ModuleType("tp_e195_" + nombre)
                m.__file__ = __file__
                exec(compile(codigo, "PI_TP_E195[" + nombre + "]", "exec"), m.__dict__)
                p = m.PythonInterface()
                p.XPluginStart()
                self.partes[nombre] = p
            except Exception as e:
                log(f"ERROR al cargar la parte {nombre}: {e!r}")
        return self.Name, self.Sig, self.Desc

    def XPluginEnable(self):
        self.activas = []
        for nombre, p in self.partes.items():
            try:
                r = p.XPluginEnable()
                if r == 0:
                    log(f"la parte {nombre} no se pudo activar (mira su registro)")
                else:
                    self.activas.append(nombre)
            except Exception as e:
                log(f"ERROR al activar la parte {nombre}: {e!r}")
        apagadas = [n for n, _ in PARTES if not ACTIVAS.get(n, False)]
        log(f"v{VERSION}: activas {len(self.activas)}: {', '.join(self.activas)}" + (f"; apagadas: {', '.join(apagadas)}" if apagadas else ""))
        return 1

    def XPluginDisable(self):
        for nombre in reversed(self.activas):
            try:
                self.partes[nombre].XPluginDisable()
            except Exception as e:
                log(f"ERROR al desactivar la parte {nombre}: {e!r}")
        self.activas = []

    def XPluginStop(self):
        for nombre, p in self.partes.items():
            try:
                p.XPluginStop()
            except Exception:
                pass
        self.partes = {}

    def XPluginReceiveMessage(self, inFromWho, inMessage, inParam):
        for nombre in self.activas:
            try:
                self.partes[nombre].XPluginReceiveMessage(inFromWho, inMessage, inParam)
            except Exception:
                pass

PARTES = []

# ---------------------------------- PARTE: arranque ----------------------------------
# Esta parte del script mantiene pulsado unos segundos el START de los motores y del APU, porque el avión necesita el mando sostenido y TP solo da un toque.
PARTES.append(("arranque", r'''import os
import time
import xp

VERSION = "1.2 (4-nov-2026)"
HOLD_MOTOR = 3.5
HOLD_APU = 1.5
ESPERA_RUN = 0.5
VERIFICA = 0.4
REINTENTOS = 3
ESPERA_REINTENTO = 0.6
ESPERA_APU_ON = 5.5
MAX_ESPERA_APU = 10.0
MAXIMO = 6.0
N2_EN_MARCHA = 30.0

COMANDOS = {
    "TP/E195/eng1_start": {"tipo": "motor", "cmd": "XCrafts/Starter_Eng_1_up_CW", "knob": "XCrafts/ERJ/engine1_starter_knob",
                           "n2": ("sim/cockpit2/engine/indicators/N2_percent", 0)},
    "TP/E195/eng2_start": {"tipo": "motor", "cmd": "XCrafts/Starter_Eng_2_up_CW", "knob": "XCrafts/ERJ/engine2_starter_knob",
                           "n2": ("sim/cockpit2/engine/indicators/N2_percent", 1)},
    "TP/E195/apu_start": {"tipo": "apu", "cmd": "XCrafts/APU_CW", "knob": "XCrafts/ERJ/APU_switch",
                          "flasher": "XCrafts/ERJ/APU_flasher", "n1": ("sim/cockpit2/electrical/APU_N1_percent", None)},
}

LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_arranque_log.txt")

def log(texto):
    linea = time.strftime("%Y-%m-%d %H:%M:%S") + " " + texto
    print("TP E195 arranque: " + linea)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 200000:
            os.replace(LOG, LOG + ".old")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except Exception:
        pass

def leer(nombre, indice=None):
    try:
        ref = xp.findDataRef(nombre)
        if ref is None:
            return None
        t = xp.getDataRefTypes(ref)
        escalar = t & (xp.Type_Int | xp.Type_Float | xp.Type_Double)
        arr = t & (xp.Type_IntArray | xp.Type_FloatArray)
        if indice is not None or (arr and not escalar):
            buf = []
            (xp.getDatavf if t & xp.Type_FloatArray else xp.getDatavi)(ref, buf, indice or 0, 1)
            return buf[0] if buf else None
        if t & xp.Type_Int:
            return xp.getDatai(ref)
        if t & xp.Type_Float:
            return xp.getDataf(ref)
        if t & xp.Type_Double:
            return xp.getDatad(ref)
    except Exception:
        return None
    return None

class PythonInterface:
    def __init__(self):
        self.Name = "TP E195 arranque"
        self.Sig = "tp.e195.arranque"
        self.Desc = "Comandos TP/E195/eng1_start, eng2_start y apu_start: mantienen el START del motor/APU del E195."
        self.creados = []
        self.seq = None
        self.bucle = None

    def XPluginStart(self):
        return self.Name, self.Sig, self.Desc

    def XPluginEnable(self):
        try:
            self.bucle = xp.createFlightLoop(self.paso, 0, None)
            for nombre in COMANDOS:
                ref = xp.createCommand(nombre, "Arranque desde Touch Portal: mantiene START (" + COMANDOS[nombre]["cmd"] + ")")
                xp.registerCommandHandler(ref, self.pulsado, 1, nombre)
                self.creados.append((ref, nombre))
            log(f"v{VERSION}: activo, {len(self.creados)} comandos creados")
            return 1
        except Exception as e:
            log(f"ERROR al activar: {e!r}")
            return 0

    def XPluginDisable(self):
        self.terminar("desactivado")
        for ref, nombre in self.creados:
            try:
                xp.unregisterCommandHandler(ref, self.pulsado, 1, nombre)
            except Exception:
                pass
        self.creados = []
        if self.bucle is not None:
            try:
                xp.destroyFlightLoop(self.bucle)
            except Exception:
                pass
            self.bucle = None
        log("desactivado")

    def XPluginStop(self):
        return None

    def XPluginReceiveMessage(self, inFromWho, inMessage, inParam):
        return None

    def pulsado(self, ref, fase, nombre):
        if fase == xp.CommandBegin:
            try:
                self.empezar(nombre)
            except Exception as e:
                log(f"ERROR al empezar {nombre}: {e!r}")
                self.terminar("error")
        return 0

    def empezar(self, nombre):
        c = COMANDOS[nombre]
        if self.seq is not None:
            log(f"{nombre}: ignorado, ya hay un arranque en curso ({self.seq['nombre']})")
            return
        real = xp.findCommand(c["cmd"])
        if real is None:
            log(f"{nombre}: no existe el comando {c['cmd']} (¿está cargado el E195?)")
            return
        ahora = xp.getElapsedTime()
        knob = leer(c["knob"])
        if c["tipo"] == "motor":
            n2 = leer(c["n2"][0], c["n2"][1])
            log(f"{nombre}: pulsado. selector={knob} N2={n2}")
            if n2 is not None and n2 >= N2_EN_MARCHA:
                log(f"{nombre}: el motor ya está en marcha (N2 {n2:.0f} %), no se hace nada")
                return
            if knob is not None and knob < 0.5:
                xp.commandOnce(real)
                log(f"{nombre}: selector en STOP, se pone en RUN")
                t_inicio = ahora + ESPERA_RUN
            else:
                t_inicio = ahora
            hold = HOLD_MOTOR
        else:
            fl = leer(c["flasher"])
            log(f"{nombre}: pulsado. APU_switch={knob} APU_flasher={fl} N1={leer(c['n1'][0])}")
            if knob is not None and knob >= 1.5:
                log(f"{nombre}: el selector del APU ya está en START, no se hace nada")
                return
            n1 = leer(c["n1"][0])
            if n1 is not None and n1 >= 90.0:
                log(f"{nombre}: el APU ya está en marcha (N1 {n1:.0f} %), no se hace nada")
                return
            if knob is not None and knob < 0.5:
                xp.commandOnce(real)
                log(f"{nombre}: APU en OFF, se pone en ON y se espera a que deje de parpadear")
                t_inicio = ahora + (ESPERA_APU_ON if fl is None else 1.0)
                esperar_flasher = fl is not None
            else:
                t_inicio = ahora
                esperar_flasher = False
            hold = HOLD_APU
        self.seq = {"nombre": nombre, "c": c, "real": real, "fase": "espera", "t_inicio": t_inicio, "hold": min(hold, MAXIMO),
                    "t_fin": None, "t_comprobar": None, "t0": ahora, "esperar_flasher": (c["tipo"] == "apu" and esperar_flasher),
                    "intentos": 0, "t_verif": None}
        xp.scheduleFlightLoop(self.bucle, -1, 1)

    def terminar(self, motivo):
        s = self.seq
        if s is None:
            return
        if s["fase"] == "manteniendo":
            try:
                xp.commandEnd(s["real"])
            except Exception:
                pass
        self.seq = None
        log(f"{s['nombre']}: terminado ({motivo})")

    def paso(self, desde_ultimo, transcurrido, contador, refcon):
        s = self.seq
        if s is None:
            return 0
        try:
            ahora = xp.getElapsedTime()
            c = s["c"]
            if s["fase"] == "espera":
                if s["esperar_flasher"]:
                    fl = leer(c["flasher"])
                    if (fl is not None and fl >= 1.5 and ahora >= s["t_inicio"]) or ahora - s["t0"] > MAX_ESPERA_APU:
                        log(f"{s['nombre']}: APU_flasher={fl} tras {ahora - s['t0']:.1f} s, se mantiene START")
                        s["esperar_flasher"] = False
                        s["t_inicio"] = ahora
                if not s["esperar_flasher"] and ahora >= s["t_inicio"]:
                    xp.commandBegin(s["real"])
                    s["fase"] = "manteniendo"
                    s["intentos"] += 1
                    s["t_fin"] = ahora + s["hold"]
                    s["t_verif"] = ahora + VERIFICA
                    log(f"{s['nombre']}: START mantenido (selector={leer(c['knob'])}, intento {s['intentos']})")
            elif s["fase"] == "manteniendo":
                if s["t_verif"] is not None and ahora >= s["t_verif"]:
                    s["t_verif"] = None
                    knob = leer(c["knob"])
                    if knob is not None and knob < 1.5:
                        xp.commandEnd(s["real"])
                        if s["intentos"] < REINTENTOS:
                            log(f"{s['nombre']}: el selector sigue en {knob}, no ha entrado START; se suelta y se repite (intento {s['intentos']} de {REINTENTOS})")
                            s["fase"] = "espera"
                            s["t_inicio"] = ahora + ESPERA_REINTENTO
                            s["esperar_flasher"] = False
                        else:
                            log(f"{s['nombre']}: no se consigue pasar a START tras {REINTENTOS} intentos (selector={knob})")
                            s["fase"] = "comprobar"
                            s["t_comprobar"] = ahora + 0.6
                        return 0.1
                if ahora >= s["t_fin"] or ahora - s["t0"] > MAX_ESPERA_APU + MAXIMO:
                    xp.commandEnd(s["real"])
                    s["fase"] = "comprobar"
                    s["t_comprobar"] = ahora + 0.6
                    log(f"{s['nombre']}: START soltado (selector={leer(c['knob'])})")
            elif s["fase"] == "comprobar":
                if ahora >= s["t_comprobar"]:
                    if c["tipo"] == "motor":
                        log(f"{s['nombre']}: tras soltar, selector={leer(c['knob'])} N2={leer(c['n2'][0], c['n2'][1])}")
                    else:
                        log(f"{s['nombre']}: tras soltar, APU_switch={leer(c['knob'])} N1={leer(c['n1'][0])}")
                    self.seq = None
                    return 0
        except Exception as e:
            log(f"ERROR en el arranque: {e!r}")
            self.terminar("error")
            return 0
        return 0.1
'''))

# ---------------------------------- PARTE: dcp ----------------------------------
# Esta parte del script maneja el panel de pantallas (DCP): BRG, PREV, WX, MINIMUMS RA/BARO y sus botones + y −.
PARTES.append(("dcp", r'''import os
import time
import xp

VERSION = "1.2 (14-nov-2026)"
SEGURIDAD = 30.0
LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_dcp_log.txt")
PASO_BARO = 10
ESPERA = 0.5
CADENCIA = 0.08

CICLOS = {
    "TP/E195/brg1_next": ("XCrafts/ERJ/BRG1", 0, 3, "BRG circulo (BRG1) desde Touch Portal"),
    "TP/E195/brg2_next": ("XCrafts/ERJ/BRG2", 0, 3, "BRG rombo (BRG2) desde Touch Portal"),
    "TP/E195/prev_next": ("XCrafts/PFD/PREV", -1, 2, "PREV desde Touch Portal"),
    "TP/E195/wx_toggle": ("XCrafts/ERJ/radar/HSI_weather_state_pilot", 0, 2, "WX en el HSI desde Touch Portal"),
    "TP/E195/mins_toggle": ("XCrafts/ERJ/RA_BARO_Mins", 0, 2, "MINIMUMS RA / BARO desde Touch Portal"),
}
MINS = {"TP/E195/mins_up": (+1, "sim/instruments/dh_ref_up", "MINIMUMS + desde Touch Portal"),
        "TP/E195/mins_dn": (-1, "sim/instruments/dh_ref_down", "MINIMUMS - desde Touch Portal")}
RA_BARO = "XCrafts/ERJ/RA_BARO_Mins"
VALOR_RA = 0
BARO_MINS = "XCrafts/ERJ/baro_altimeter_minimums"

def log(texto):
    linea = time.strftime("%Y-%m-%d %H:%M:%S") + " " + texto
    print("TP E195 dcp: " + linea)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 200000:
            os.replace(LOG, LOG + ".old")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except Exception:
        pass

class Dato:
    def __init__(self, nombre):
        self.nombre = nombre
        self.ref = None

    def _ref(self):
        if self.ref is None:
            self.ref = xp.findDataRef(self.nombre)
        return self.ref

    def leer(self):
        r = self._ref()
        if r is None:
            raise RuntimeError(f"no existe {self.nombre}")
        t = xp.getDataRefTypes(r)
        if t & xp.Type_Int:
            return xp.getDatai(r)
        if t & xp.Type_Float:
            return xp.getDataf(r)
        if t & xp.Type_Double:
            return xp.getDatad(r)
        if t & xp.Type_FloatArray:
            v = []
            xp.getDatavf(r, v, 0, 1)
            return v[0]
        if t & xp.Type_IntArray:
            v = []
            xp.getDatavi(r, v, 0, 1)
            return v[0]
        raise RuntimeError(f"tipo {t} no soportado en {self.nombre}")

    def escribir(self, valor):
        r = self._ref()
        t = xp.getDataRefTypes(r)
        if t & xp.Type_Int:
            xp.setDatai(r, int(round(valor)))
        elif t & xp.Type_Float:
            xp.setDataf(r, float(valor))
        elif t & xp.Type_Double:
            xp.setDatad(r, float(valor))
        elif t & xp.Type_FloatArray:
            xp.setDatavf(r, [float(valor)], 0, 1)
        elif t & xp.Type_IntArray:
            xp.setDatavi(r, [int(round(valor))], 0, 1)

class PythonInterface:
    def __init__(self):
        self.Name = "TP E195 DCP"
        self.Sig = "tp.e195.dcp"
        self.Desc = "Botones BRG, PREV, WX y MINIMUMS del panel de pantallas para Touch Portal."
        self.propios = []
        self.datos = {}
        self.repite = {}
        self.mantenido = None
        self.bucle = None

    def dato(self, nombre):
        if nombre not in self.datos:
            self.datos[nombre] = Dato(nombre)
        return self.datos[nombre]

    def XPluginStart(self):
        return self.Name, self.Sig, self.Desc

    def XPluginEnable(self):
        try:
            for nombre, (_, _, _, desc) in CICLOS.items():
                ref = xp.createCommand(nombre, desc)
                xp.registerCommandHandler(ref, self.ciclo, 1, nombre)
                self.propios.append((ref, nombre, self.ciclo))
            for nombre, (_, _, desc) in MINS.items():
                ref = xp.createCommand(nombre, desc)
                xp.registerCommandHandler(ref, self.minimos, 1, nombre)
                self.propios.append((ref, nombre, self.minimos))
            for nombre, (_, _, desc) in MINS.items():
                for fin, h in (("/begin", self.mins_begin), ("/end", self.mins_end)):
                    ref = xp.createCommand(nombre + fin, desc + " (" + fin[1:] + ")")
                    xp.registerCommandHandler(ref, h, 1, nombre)
                    self.propios.append((ref, nombre, h))
            self.bucle = xp.createFlightLoop(self.repetir, 0, None)
            log(f"v{VERSION}: activo, {len(self.propios)} comandos creados")
            return 1
        except Exception as e:
            log(f"ERROR al activar: {e!r}")
            return 0

    def XPluginDisable(self):
        for ref, nombre, h in self.propios:
            try:
                xp.unregisterCommandHandler(ref, h, 1, nombre)
            except Exception:
                pass
        self.propios = []
        if self.bucle is not None:
            try:
                xp.destroyFlightLoop(self.bucle)
            except Exception:
                pass
            self.bucle = None

    def XPluginStop(self):
        pass

    def XPluginReceiveMessage(self, *args):
        pass

    def ciclo(self, ref, fase, nombre):
        if fase != 0:
            return 0
        dr, mn, mx, _ = CICLOS[nombre]
        try:
            d = self.dato(dr)
            v = int(round(d.leer()))
            n = v + 1
            if n >= mx or n < mn:
                n = mn
            d.escribir(n)
            log(f"{nombre}: {dr} {v} -> {n}")
        except Exception as e:
            log(f"ERROR {nombre}: {e!r}")
        return 0

    def paso_minimos(self, nombre):
        signo, cmd_ra, _ = MINS[nombre]
        ra = int(round(self.dato(RA_BARO).leer()))
        if ra == VALOR_RA:
            c = xp.findCommand(cmd_ra)
            if c is not None:
                xp.commandOnce(c)
            return f"RA {cmd_ra}"
        d = self.dato(BARO_MINS)
        v = d.leer()
        n = max(0, min(10000, v + signo * PASO_BARO))
        d.escribir(n)
        return f"BARO {v:.0f} -> {n:.0f}"

    def minimos(self, ref, fase, nombre):
        try:
            ahora = time.monotonic()
            if fase == 0:
                txt = self.paso_minimos(nombre)
                self.repite[nombre] = ahora + ESPERA
                log(f"{nombre}: {txt}")
            elif fase == 1:
                if ahora >= self.repite.get(nombre, ahora + 1):
                    self.paso_minimos(nombre)
                    self.repite[nombre] = ahora + CADENCIA
            else:
                self.repite.pop(nombre, None)
        except Exception as e:
            log(f"ERROR {nombre}: {e!r}")
        return 0

    def mins_begin(self, ref, fase, nombre):
        if fase != 0:
            return 0
        try:
            txt = self.paso_minimos(nombre)
            ahora = time.monotonic()
            self.mantenido = (nombre, ahora, ahora + ESPERA)
            xp.scheduleFlightLoop(self.bucle, -1, 1)
            log(f"{nombre}/begin: {txt}")
        except Exception as e:
            log(f"ERROR {nombre}/begin: {e!r}")
        return 0

    def mins_end(self, ref, fase, nombre):
        if fase == 0 and self.mantenido and self.mantenido[0] == nombre:
            self.mantenido = None
            try:
                log(f"{nombre}/end: {self.valor_actual()}")
            except Exception:
                pass
        return 0

    def valor_actual(self):
        ra = int(round(self.dato(RA_BARO).leer()))
        if ra == VALOR_RA:
            return "RA"
        return f"BARO {self.dato(BARO_MINS).leer():.0f}"

    def repetir(self, desde, tiempo, contador, refcon):
        if not self.mantenido:
            return 0
        nombre, inicio, siguiente = self.mantenido
        ahora = time.monotonic()
        if ahora - inicio > SEGURIDAD:
            log(f"{nombre}: sin /end en {SEGURIDAD:.0f} s, paro")
            self.mantenido = None
            return 0
        if ahora >= siguiente:
            try:
                self.paso_minimos(nombre)
            except Exception as e:
                log(f"ERROR {nombre} repetir: {e!r}")
                self.mantenido = None
                return 0
            self.mantenido = (nombre, inicio, ahora + CADENCIA)
        return -1
'''))

# ---------------------------------- PARTE: mantener ----------------------------------
# Esta parte del script repite + y − mientras se mantiene pulsado el botón de TP en BARO, SPEED, HDG, CRS, V/S y FPA.
PARTES.append(("mantener", r'''import os
import time
import xp

VERSION = "1.3 (14-nov-2026)"
RETARDO = 0.5
ACELERA = 2.0
MAXIMO = 30.0

COMANDOS = {
    "sim/instruments/barometer_up": (0.12, 0.06),
    "sim/instruments/barometer_down": (0.12, 0.06),
    "XCrafts/ERJ/SPD_up_1": (0.12, 0.05),
    "XCrafts/ERJ/SPD_dn_1": (0.12, 0.05),
    "sim/autopilot/heading_up": (0.10, 0.04),
    "sim/autopilot/heading_down": (0.10, 0.04),
    "sim/radios/obs1_up": (0.10, 0.04),
    "sim/radios/obs1_down": (0.10, 0.04),
    "XCrafts/ERJ/VS_up_100": (0.15, 0.08),
    "XCrafts/ERJ/VS_dn_100": (0.15, 0.08),
    "XCrafts/ERJ/FPA_up_pt_one": (0.12, 0.06),
    "XCrafts/ERJ/FPA_dn_pt_one": (0.12, 0.06),
}

LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_mantener_log.txt")

def log(texto):
    linea = time.strftime("%Y-%m-%d %H:%M:%S") + " " + texto
    print("TP E195 mantener: " + linea)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 200000:
            os.replace(LOG, LOG + ".old")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except Exception:
        pass

class PythonInterface:
    def __init__(self):
        self.Name = "TP E195 mantener pulsado"
        self.Sig = "tp.e195.mantener"
        self.Desc = "Crea <comando>/begin y /end para repetir los + y - del E195 mientras se mantiene pulsado en Touch Portal."
        self.creados = []
        self.activo = None
        self.bucle = None

    def XPluginStart(self):
        return self.Name, self.Sig, self.Desc

    def XPluginEnable(self):
        try:
            self.bucle = xp.createFlightLoop(self.repetir, 0, None)
            for nombre in COMANDOS:
                for sufijo, inicio in (("/begin", True), ("/end", False)):
                    ref = xp.createCommand(nombre + sufijo, ("Empieza " if inicio else "Termina ") + nombre + " (TP E195 mantener)")
                    funcion = self.manejador_inicio if inicio else self.manejador_fin
                    xp.registerCommandHandler(ref, funcion, 1, nombre)
                    self.creados.append((ref, funcion, nombre))
            log(f"v{VERSION}: activo, {len(self.creados)} comandos creados")
            return 1
        except Exception as e:
            log(f"ERROR al activar: {e!r}")
            return 0

    def XPluginDisable(self):
        self.parar("desactivado")
        for ref, funcion, nombre in self.creados:
            try:
                xp.unregisterCommandHandler(ref, funcion, 1, nombre)
            except Exception:
                pass
        self.creados = []
        if self.bucle is not None:
            try:
                xp.destroyFlightLoop(self.bucle)
            except Exception:
                pass
            self.bucle = None
        log("desactivado")

    def XPluginStop(self):
        return None

    def XPluginReceiveMessage(self, inFromWho, inMessage, inParam):
        return None

    def manejador_inicio(self, ref, fase, nombre):
        if fase == xp.CommandBegin:
            self.empezar(nombre)
        return 0

    def manejador_fin(self, ref, fase, nombre):
        if fase == xp.CommandBegin:
            if self.activo is not None and self.activo["nombre"] == nombre:
                self.parar("soltado")
        return 0

    def empezar(self, nombre):
        if self.activo is not None:
            self.parar("otro botón")
        ref = xp.findCommand(nombre)
        if ref is None:
            log(f"no existe el comando {nombre}")
            return
        xp.commandOnce(ref)
        ahora = xp.getElapsedTime()
        normal, rapido = COMANDOS[nombre]
        self.activo = {"nombre": nombre, "ref": ref, "t0": ahora, "siguiente": ahora + RETARDO,
                       "normal": normal, "rapido": rapido, "pasos": 1}
        xp.scheduleFlightLoop(self.bucle, -1, 1)

    def parar(self, motivo):
        a = self.activo
        if a is None:
            return
        self.activo = None
        log(f"{a['nombre']}: {a['pasos']} paso(s), {xp.getElapsedTime() - a['t0']:.1f} s ({motivo})")

    def repetir(self, desde_ultimo, transcurrido, contador, refcon):
        a = self.activo
        if a is None:
            return 0
        ahora = xp.getElapsedTime()
        if ahora - a["t0"] > MAXIMO:
            self.parar("seguridad 30 s")
            return 0
        if ahora >= a["siguiente"]:
            xp.commandOnce(a["ref"])
            a["pasos"] += 1
            rapido = ahora - a["t0"] > RETARDO + ACELERA
            a["siguiente"] = ahora + (a["rapido"] if rapido else a["normal"])
        return -1
'''))

# ---------------------------------- PARTE: cdu ----------------------------------
# Esta parte del script hace el basculante BRT / DIM del CDU (brillo de la pantalla) y avisa a TP de su posición.
PARTES.append(("cdu", r'''import os
import time
import xp

VERSION = "1.1 (13-nov-2026)"
DATO = "TP/E195/cdu1_rocker"
BOTONES = {"TP/E195/cdu1_brt": ("XCrafts/ERJ/CDU_1/Key_BRT", 1, "BRT del CDU 1 desde Touch Portal"),
           "TP/E195/cdu1_dim": ("XCrafts/ERJ/CDU_1/Key_DIM", 2, "DIM del CDU 1 desde Touch Portal")}
VUELTA = 1.2

LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_cdu_log.txt")

def log(texto):
    linea = time.strftime("%Y-%m-%d %H:%M:%S") + " " + texto
    print("TP E195 cdu: " + linea)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 200000:
            os.replace(LOG, LOG + ".old")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except Exception:
        pass

class PythonInterface:
    def __init__(self):
        self.Name = "TP E195 CDU"
        self.Sig = "tp.e195.cdu"
        self.Desc = "Basculante BRT/DIM del CDU 1 para Touch Portal (dato TP/E195/cdu1_rocker)."
        self.valor = 0
        self.acceso = None
        self.bucle = None
        self.propios = []
        self.avion = {}

    def XPluginStart(self):
        return self.Name, self.Sig, self.Desc

    def XPluginEnable(self):
        try:
            self.acceso = xp.registerDataAccessor(DATO, dataType=xp.Type_Int, writable=0,
                                                  readInt=self.leer, readRefCon=None)
            self.bucle = xp.createFlightLoop(self.volver, 0, None)
            for nombre, (_, _, desc) in BOTONES.items():
                ref = xp.createCommand(nombre, desc)
                xp.registerCommandHandler(ref, self.pulsado, 1, nombre)
                self.propios.append((ref, nombre))
            try:
                drt = xp.findPluginBySignature("xplanesdk.examples.DataRefEditor")
                if drt is not None and drt >= 0:
                    xp.sendMessageToPlugin(drt, 0x01000000, DATO)
            except Exception:
                pass
            log(f"v{VERSION}: activo, dato {DATO} y {len(self.propios)} comandos creados")
            return 1
        except Exception as e:
            log(f"ERROR al activar: {e!r}")
            return 0

    def XPluginDisable(self):
        for ref, nombre in self.propios:
            try:
                xp.unregisterCommandHandler(ref, self.pulsado, 1, nombre)
            except Exception:
                pass
        self.propios = []
        if self.bucle is not None:
            try:
                xp.destroyFlightLoop(self.bucle)
            except Exception:
                pass
            self.bucle = None
        if self.acceso is not None:
            try:
                xp.unregisterDataAccessor(self.acceso)
            except Exception:
                pass
            self.acceso = None
        self.valor = 0
        self.avion = {}
        log("desactivado")

    def XPluginStop(self):
        return None

    def XPluginReceiveMessage(self, inFromWho, inMessage, inParam):
        return None

    def leer(self, refcon):
        return self.valor

    def pulsado(self, ref, fase, nombre):
        try:
            cmd, inclinado, _ = BOTONES[nombre]
            if fase == 0:
                self.valor = inclinado
                xp.scheduleFlightLoop(self.bucle, 0, 1)
                r = self.avion.get(cmd) or xp.findCommand(cmd)
                if r:
                    self.avion[cmd] = r
                    xp.commandOnce(r)
                else:
                    log(f"no existe {cmd} (¿está cargado el E195?)")
            elif fase == 2:
                xp.scheduleFlightLoop(self.bucle, VUELTA, 1)
        except Exception as e:
            log(f"ERROR en {nombre}: {e!r}")
        return 1

    def volver(self, desde_ultimo, transcurrido, contador, refcon):
        self.valor = 0
        return 0
'''))

# ---------------------------------- PARTE: toconfig ----------------------------------
# Esta parte del script hace la prueba T/O CONFIG y le dice a TP si el resultado es OK o NO OK.
PARTES.append(("toconfig", r'''import os
import time
import xp

VERSION = "1.1 (19-nov-2026)"
COMANDO = "XCrafts/ERJ/takeoff"
PROPIO = "TP/E195/to_config_test"
DATO = "TP/E195/to_config_result"
AVISOS = ["XCrafts/ERJ/alerts_message_%02d" % i for i in range(16)]
VENTANA = 1.5

LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_toconfig_log.txt")

def log(texto):
    linea = time.strftime("%Y-%m-%d %H:%M:%S") + " " + texto
    print("TP E195 toconfig: " + linea)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 200000:
            os.replace(LOG, LOG + ".old")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except Exception:
        pass

class PythonInterface:
    def __init__(self):
        self.Name = "TP E195 T/O CONFIG"
        self.Sig = "tp.e195.toconfig"
        self.Desc = "Pone en TP/E195/to_config_result el resultado del botón T/O CONFIG (1 OK, 2 NO OK)."
        self.resultado = 0
        self.fin = None
        self.antes = set()
        self.cmd = None
        self.propio = None
        self.acceso = None
        self.bucle = None
        self.busqueda = None
        self.avisos = []

    def XPluginStart(self):
        return self.Name, self.Sig, self.Desc

    def XPluginEnable(self):
        try:
            self.acceso = xp.registerDataAccessor(DATO, dataType=xp.Type_Int, writable=0,
                                                  readInt=self.leer, readRefCon=None)
            self.bucle = xp.createFlightLoop(self.mirar, 0, None)
            self.propio = xp.createCommand(PROPIO, "T/O CONFIG desde Touch Portal (manda " + COMANDO + ")")
            xp.registerCommandHandler(self.propio, self.pulsado_tp, 1, None)
            self.busqueda = xp.createFlightLoop(self.enganchar, 0, None)
            xp.scheduleFlightLoop(self.busqueda, -1, 1)
            try:
                drt = xp.findPluginBySignature("xplanesdk.examples.DataRefEditor")
                if drt is not None and drt >= 0:
                    xp.sendMessageToPlugin(drt, 0x01000000, DATO)
            except Exception:
                pass
            log(f"v{VERSION}: activo, dato {DATO} y comando {PROPIO} creados")
            return 1
        except Exception as e:
            log(f"ERROR al activar: {e!r}")
            return 0

    def XPluginDisable(self):
        if self.cmd is not None:
            try:
                xp.unregisterCommandHandler(self.cmd, self.pulsado, 1, None)
            except Exception:
                pass
            self.cmd = None
        if self.propio is not None:
            try:
                xp.unregisterCommandHandler(self.propio, self.pulsado_tp, 1, None)
            except Exception:
                pass
            self.propio = None
        for nombre in ("bucle", "busqueda"):
            if getattr(self, nombre) is not None:
                try:
                    xp.destroyFlightLoop(getattr(self, nombre))
                except Exception:
                    pass
                setattr(self, nombre, None)
        if self.acceso is not None:
            try:
                xp.unregisterDataAccessor(self.acceso)
            except Exception:
                pass
            self.acceso = None
        self.resultado = 0
        self.fin = None
        log("desactivado")

    def XPluginStop(self):
        return None

    def XPluginReceiveMessage(self, inFromWho, inMessage, inParam):
        return None

    def leer(self, refcon):
        return self.resultado

    def enganchar(self, desde_ultimo, transcurrido, contador, refcon):
        try:
            ref = xp.findCommand(COMANDO)
            if ref is None:
                return 2.0
            self.cmd = ref
            xp.registerCommandHandler(self.cmd, self.pulsado, 1, None)
            log(f"comando {COMANDO} encontrado y vigilado")
        except Exception as e:
            log(f"ERROR al vigilar {COMANDO}: {e!r}")
        return 0

    def pulsado(self, ref, fase, refcon):
        if fase == xp.CommandBegin:
            log(f"visto {COMANDO}")
            self.empezar()
        return 1

    def pulsado_tp(self, ref, fase, refcon):
        if fase == xp.CommandBegin:
            log(f"pulsado {PROPIO}")
            self.empezar()
            ref = self.cmd or xp.findCommand(COMANDO)
            if ref is None:
                log(f"no existe {COMANDO}")
            else:
                xp.commandOnce(ref)
        return 0

    def empezar(self):
        try:
            if not self.avisos:
                self.buscar_avisos()
            self.resultado = 0
            self.antes = set(self.encendidos())
            if self.antes:
                log("avisos ya encendidos al pulsar (no cuentan): " + ", ".join(sorted(self.antes)))
            self.fin = xp.getElapsedTime() + VENTANA
            xp.scheduleFlightLoop(self.bucle, -1, 1)
        except Exception as e:
            log(f"ERROR al empezar: {e!r}")

    def buscar_avisos(self):
        self.avisos = []
        for nombre in AVISOS:
            ref = xp.findDataRef(nombre)
            if ref is not None:
                self.avisos.append((nombre, ref, xp.getDataRefTypes(ref)))
        if len(self.avisos) != len(AVISOS):
            log(f"solo se encuentran {len(self.avisos)} de {len(AVISOS)} alerts_message")

    def valor(self, ref, tipo):
        if tipo & xp.Type_Int:
            return xp.getDatai(ref)
        if tipo & xp.Type_Float:
            return xp.getDataf(ref)
        if tipo & xp.Type_Double:
            return xp.getDatad(ref)
        return 0

    def encendidos(self):
        return [nombre[-2:] for nombre, ref, tipo in self.avisos if self.valor(ref, tipo)]

    def mirar(self, desde_ultimo, transcurrido, contador, refcon):
        if self.fin is None:
            return 0
        try:
            activos = self.encendidos()
        except Exception as e:
            log(f"ERROR al leer avisos: {e!r}")
            activos = []
        nuevos = [a for a in activos if a not in self.antes]
        if nuevos:
            self.resultado = 2
            self.fin = None
            log("T/O CONFIG: NO OK (avisos nuevos " + ", ".join(nuevos) + ")")
            return 0
        if xp.getElapsedTime() >= self.fin and ({"02", "06"} & self.antes & set(activos)):
            self.resultado = 2
            self.fin = None
            log("T/O CONFIG: NO OK (siguen 02/06 de antes)")
            return 0
        if xp.getElapsedTime() >= self.fin:
            self.resultado = 1
            self.fin = None
            log(f"T/O CONFIG: OK (ningún aviso en {VENTANA} s)")
            return 0
        return -1
'''))

# ---------------------------------- PARTE: trim ----------------------------------
# Esta parte del script mueve el PITCH TRIM a pasos de 0.1 con los botones PITCH UP y PITCH DOWN de TP.
PARTES.append(("trim", r'''import os
import time
import xp

VERSION = "1.0 (10-nov-2026)"
PASO = 0.1
MAXIMO = 3.0
DATO = "sim/flightmodel2/controls/stabilizer_deflection_degrees"
COMANDOS = {
    "TP/E195/pitch_trim_up_step": ("sim/flight_controls/pitch_trim_up", "PITCH TRIM UP 0.1 (TP E195)"),
    "TP/E195/pitch_trim_dn_step": ("sim/flight_controls/pitch_trim_down", "PITCH TRIM DN 0.1 (TP E195)"),
}

LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_trim_log.txt")

def log(texto):
    linea = time.strftime("%Y-%m-%d %H:%M:%S") + " " + texto
    print("TP E195 trim: " + linea)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 200000:
            os.replace(LOG, LOG + ".old")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except Exception:
        pass

class PythonInterface:
    def __init__(self):
        self.Name = "TP E195 pitch trim 0.1"
        self.Sig = "tp.e195.trim"
        self.Desc = "Pasos de 0.1 del PITCH TRIM del E195 para Touch Portal."
        self.creados = []
        self.activo = None
        self.bucle = None
        self.dato = None

    def XPluginStart(self):
        return self.Name, self.Sig, self.Desc

    def XPluginEnable(self):
        try:
            self.dato = xp.findDataRef(DATO)
            self.bucle = xp.createFlightLoop(self.vigilar, 0, None)
            for nombre, (avion, desc) in COMANDOS.items():
                ref = xp.createCommand(nombre, desc)
                xp.registerCommandHandler(ref, self.manejador, 1, nombre)
                self.creados.append((ref, nombre))
            log(f"v{VERSION}: activo, {len(self.creados)} comandos creados, dato {'OK' if self.dato else 'NO ENCONTRADO'}")
            return 1
        except Exception as e:
            log(f"ERROR al activar: {e!r}")
            return 0

    def XPluginDisable(self):
        self.soltar("desactivado")
        for ref, nombre in self.creados:
            try:
                xp.unregisterCommandHandler(ref, self.manejador, 1, nombre)
            except Exception:
                pass
        self.creados = []
        if self.bucle is not None:
            try:
                xp.destroyFlightLoop(self.bucle)
            except Exception:
                pass
            self.bucle = None
        log("desactivado")

    def XPluginStop(self):
        return None

    def XPluginReceiveMessage(self, inFromWho, inMessage, inParam):
        return None

    def manejador(self, ref, fase, nombre):
        if fase == xp.CommandBegin:
            self.empezar(nombre)
        return 0

    def empezar(self, nombre):
        if self.activo is not None:
            self.soltar("otra pulsación")
        avion = xp.findCommand(COMANDOS[nombre][0])
        if avion is None or self.dato is None:
            log(f"{nombre}: falta el comando o el dato")
            return
        v0 = xp.getDataf(self.dato)
        self.activo = {"nombre": nombre, "ref": avion, "t0": xp.getElapsedTime(), "v0": v0, "objetivo": None, "ultimo": v0}
        xp.commandBegin(avion)
        xp.scheduleFlightLoop(self.bucle, -1, 1)

    def soltar(self, motivo):
        a = self.activo
        if a is None:
            return
        self.activo = None
        try:
            xp.commandEnd(a["ref"])
        except Exception as e:
            log(f"ERROR al soltar: {e!r}")
        v = xp.getDataf(self.dato) if self.dato else 0.0
        log(f"{a['nombre']}: {a['v0']:.3f} -> {v:.3f} en {xp.getElapsedTime() - a['t0']:.2f} s ({motivo})")

    def vigilar(self, desde_ultimo, transcurrido, contador, refcon):
        a = self.activo
        if a is None:
            return 0
        if xp.getElapsedTime() - a["t0"] > MAXIMO:
            self.soltar("seguridad 3 s")
            return 0
        v = xp.getDataf(self.dato)
        delta = v - a["ultimo"]
        a["ultimo"] = v
        if a["objetivo"] is None:
            if abs(v - a["v0"]) < 1e-6:
                return -1
            sentido = 1.0 if v > a["v0"] else -1.0
            a["sentido"] = sentido
            a["objetivo"] = round(round(a["v0"] / PASO) * PASO + sentido * PASO, 3)
        s, obj = a["sentido"], a["objetivo"]
        falta = (obj - v) * s
        if falta <= 0.003 or (delta * s > 0 and falta < abs(delta) / 2):
            self.soltar("paso hecho")
            return 0
        return -1
'''))

# ---------------------------------- PARTE: vistas ----------------------------------
# Esta parte del script da comandos de vista (HUD, aterrizaje, exterior, FMS) que en X-Plane no tienen tecla.
PARTES.append(("vistas", r'''import os
import time
import xp

VERSION = "1.0 (10-nov-2026)"
TIPO_VISTA = "sim/graphics/view/view_type"
TIPO_HUD_POR_DEFECTO = 1023

SECUENCIAS = {
    "TP/E195/view_landing": ("LANDING VIEW (TP E195)", [
        ("cmd", "sim/view/3d_cockpit_cmnd_look"), ("wait", 0.05),
        ("hold", "sim/general/up", 0.30)]),
    "TP/E195/view_exterior": ("EXTERIOR VIEW (TP E195)", [
        ("cmd", "sim/view/chase"), ("wait", 0.03),
        ("hold", "sim/general/up", 0.10), ("wait", 0.03),
        ("hold", "sim/general/up", 0.10), ("wait", 0.03),
        ("hold", "sim/general/up", 0.10), ("wait", 0.03),
        ("hold", "sim/general/up", 0.10)]),
    "TP/E195/view_fms": ("FMS VIEW (TP E195)", [
        ("cmd", "sim/view/default_view"), ("wait", 0.075),
        ("hold", "sim/general/up", 0.10), ("wait", 0.025),
        ("hold", "sim/general/up", 0.10), ("wait", 0.025),
        ("hold", "sim/general/hat_switch_down", 0.80)]),
}
HUD = "TP/E195/view_hud"

LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_vistas_log.txt")

def log(texto):
    linea = time.strftime("%Y-%m-%d %H:%M:%S") + " " + texto
    print("TP E195 vistas: " + linea)
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 200000:
            os.replace(LOG, LOG + ".old")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(linea + "\n")
    except Exception:
        pass

class PythonInterface:
    def __init__(self):
        self.Name = "TP E195 vistas"
        self.Sig = "tp.e195.vistas"
        self.Desc = "Botones de vista del E195 para Touch Portal, sin teclas."
        self.creados = []
        self.bucle = None
        self.tipo = None
        self.tipo_hud = TIPO_HUD_POR_DEFECTO
        self.pasos = []
        self.nombre = None
        self.t_paso = 0.0
        self.mantenido = None
        self.aprender_hud = 0

    def XPluginStart(self):
        return self.Name, self.Sig, self.Desc

    def XPluginEnable(self):
        try:
            self.tipo = xp.findDataRef(TIPO_VISTA)
            self.bucle = xp.createFlightLoop(self.vigilar, 0, None)
            nombres = [(HUD, "HUD / COCKPIT VIEW (TP E195)")] + [(n, d) for n, (d, _) in SECUENCIAS.items()]
            for nombre, desc in nombres:
                ref = xp.createCommand(nombre, desc)
                xp.registerCommandHandler(ref, self.manejador, 1, nombre)
                self.creados.append((ref, nombre))
            log(f"v{VERSION}: activo, {len(self.creados)} comandos, vista actual {self.vista()}")
            return 1
        except Exception as e:
            log(f"ERROR al activar: {e!r}")
            return 0

    def XPluginDisable(self):
        self.cortar("desactivado")
        for ref, nombre in self.creados:
            try:
                xp.unregisterCommandHandler(ref, self.manejador, 1, nombre)
            except Exception:
                pass
        self.creados = []
        if self.bucle is not None:
            try:
                xp.destroyFlightLoop(self.bucle)
            except Exception:
                pass
            self.bucle = None
        log("desactivado")

    def XPluginStop(self):
        return None

    def XPluginReceiveMessage(self, inFromWho, inMessage, inParam):
        return None

    def vista(self):
        try:
            return xp.getDatai(self.tipo) if self.tipo else -1
        except Exception:
            return -1

    def una_vez(self, comando):
        ref = xp.findCommand(comando)
        if ref is None:
            log(f"no existe el comando {comando}")
            return
        xp.commandOnce(ref)

    def manejador(self, ref, fase, nombre):
        if fase != xp.CommandBegin:
            return 0
        try:
            if nombre == HUD:
                self.boton_hud()
            else:
                self.empezar(nombre)
        except Exception as e:
            log(f"ERROR en {nombre}: {e!r}")
        return 0

    def boton_hud(self):
        self.cortar("botón HUD")
        antes = self.vista()
        if antes == self.tipo_hud:
            self.una_vez("sim/view/3d_cockpit_cmnd_look")
            log(f"HUD: estaba en HUD ({antes}) -> cabina 3D")
        else:
            self.una_vez("sim/view/forward_with_hud")
            self.aprender_hud = 3
            xp.scheduleFlightLoop(self.bucle, -1, 1)
            log(f"HUD: estaba en vista {antes} -> HUD")

    def empezar(self, nombre):
        self.cortar("otra vista")
        self.nombre = nombre
        self.pasos = list(SECUENCIAS[nombre][1])
        self.t_paso = 0.0
        log(f"{nombre}: empieza (vista antes {self.vista()})")
        xp.scheduleFlightLoop(self.bucle, -1, 1)

    def soltar_mantenido(self):
        if self.mantenido is not None:
            try:
                xp.commandEnd(self.mantenido)
            except Exception as e:
                log(f"ERROR al soltar: {e!r}")
            self.mantenido = None

    def cortar(self, motivo):
        if self.pasos or self.mantenido is not None:
            log(f"{self.nombre}: cortado ({motivo})")
        self.soltar_mantenido()
        self.pasos = []
        self.nombre = None

    def vigilar(self, desde_ultimo, transcurrido, contador, refcon):
        if self.aprender_hud > 0:
            self.aprender_hud -= 1
            if self.aprender_hud == 0:
                v = self.vista()
                if v != self.tipo_hud:
                    log(f"HUD: el tipo de vista HUD es {v} (antes creía {self.tipo_hud})")
                    self.tipo_hud = v
        ahora = xp.getElapsedTime()
        if self.pasos or self.mantenido is not None:
            if ahora >= self.t_paso:
                self.soltar_mantenido()
                if self.pasos:
                    paso = self.pasos.pop(0)
                    if paso[0] == "cmd":
                        self.una_vez(paso[1])
                        self.t_paso = ahora
                    elif paso[0] == "wait":
                        self.t_paso = ahora + paso[1]
                    elif paso[0] == "hold":
                        ref = xp.findCommand(paso[1])
                        if ref is None:
                            log(f"no existe el comando {paso[1]}")
                            self.t_paso = ahora
                        else:
                            xp.commandBegin(ref)
                            self.mantenido = ref
                            self.t_paso = ahora + paso[2]
                if not self.pasos and self.mantenido is None:
                    log(f"{self.nombre}: hecho (vista {self.vista()})")
                    self.nombre = None
        if self.pasos or self.mantenido is not None or self.aprender_hud > 0:
            return -1
        return 0
'''))

# ---------------------------------- PARTE: webcdu ----------------------------------
# Esta parte del script sirve en el puerto 8195 la página web del CDU 1 (pantalla y teclado) que se ve en el WebView de la página MCDU E-195 de TP, y manda al avión las teclas que se pulsan. También publica la IP del PC en TP/E195/ip1..ip4 para que TP cargue siempre la dirección buena.
PARTES.append(("webcdu", r'''import os, time, json, socket, threading, queue
from urllib.parse import urlparse, parse_qs
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import xp

VERSION = "1.6 (10-dic-2026, aspecto realista)"
PUERTO = 8195
NOMBRES = ["XCrafts/FMS/CDU_1_%02d" % i for i in range(1, 71)] + ["XCrafts/FMS/CDU_1_ScratchPad", "XCrafts/FMS/CDU_1_MessagePad", "XCrafts/FMS/data_count1", "XCrafts/FMS/message_count1", "XCrafts/FMS/power_stat"]
LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_webcdu_log.txt")

def log(t):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + t + "\n")
    except Exception:
        pass

def mi_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "?"

DATOS = {"ip": "?", "valores": [], "tipos": [], "n": 0}
CANDADO = threading.Lock()
CAMBIO = threading.Condition(CANDADO)
COLA = queue.Queue()
PREFIJO = "XCrafts/ERJ/CDU_1/"

PAGINA = r"""<!doctype html><html lang="zxx" translate="no" class="notranslate"><head><meta charset="utf-8">
<meta name="google" content="notranslate">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>CDU E-195</title><style>
*{box-sizing:border-box;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;background:#050505;overflow:hidden;font-family:Arial,Helvetica,sans-serif}
#cdu{position:absolute;left:0;top:0;transform-origin:0 0;display:flex;gap:10px;padding:26px 30px;border-radius:22px;
 background:
  url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='300'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .10 0'/%3E%3C/filter%3E%3Crect width='300' height='300' filter='url(%23n)'/%3E%3C/svg%3E"),
  linear-gradient(160deg,#a9b1b6 0%,#99a2a7 50%,#8e979c 100%);
 box-shadow:inset 0 2px 0 rgba(255,255,255,.35),inset 0 -3px 6px rgba(0,0,0,.45),inset 0 0 0 2px #5d6569,0 0 0 3px #1a1c1e}
.tor{position:absolute;width:30px;height:30px;border-radius:50%;pointer-events:none;
 background:radial-gradient(circle at 40% 35%,#9aa1a6,#4d5357 55%,#2a2e31 72%,#15181a 100%);box-shadow:0 1px 2px rgba(255,255,255,.3),inset 0 -2px 3px rgba(0,0,0,.6)}
.tor:after{content:"";position:absolute;left:4px;right:4px;top:13px;height:4px;background:#1b1e20;border-radius:2px;transform:rotate(-35deg);box-shadow:0 1px 0 rgba(255,255,255,.25)}
.tor.a{left:7px;top:7px}.tor.b{right:7px;top:7px}.tor.c{left:7px;bottom:7px}.tor.d{right:7px;bottom:7px}
body.v #cdu{flex-direction:column;width:600px;height:990px}
body.h #cdu{flex-direction:row;width:1220px;height:620px}
#arriba{display:flex;gap:6px;flex:0 0 auto;padding:10px 6px;border-radius:26px;
 background:linear-gradient(#7c858a,#6f787d);box-shadow:inset 0 3px 8px rgba(0,0,0,.6),0 1px 0 rgba(255,255,255,.35)}
body.v #arriba{height:470px} body.h #arriba{width:640px;height:604px}
.lados{display:flex;flex-direction:column;width:52px;flex:0 0 52px}
#pant{flex:1;background:radial-gradient(ellipse at 50% 40%,#06090a,#000 70%);border:10px solid #2c3033;border-radius:16px;padding:8px 6px;box-shadow:inset 0 0 18px rgba(0,0,0,1),0 0 0 2px #15181a,0 2px 0 3px rgba(255,255,255,.18);
 font-family:"Consolas","Courier New",monospace;color:#fff;display:grid;grid-template-columns:repeat(24,minmax(0,1fr));grid-template-rows:repeat(14,minmax(0,1fr));min-width:0;overflow:hidden}
.c{display:flex;align-items:center;justify-content:center;white-space:pre;font-size:var(--g);line-height:1;overflow:visible;min-width:0}
.cx{display:inline-block;width:0.56em;height:0.72em;border:0.08em solid currentColor}
.p{font-size:var(--p)}
#pant{position:relative}.ln{position:absolute;display:none;background:#fff;pointer-events:none}
.ln.h{left:0;right:0;top:0;height:2px;margin-top:-1px}.ln.v{top:0;bottom:0;left:0;width:2px;margin-left:-1px}
#pant.radio1 .ln.r1{display:block}
.rd{display:inline-block;width:0.62em;height:0.62em;border:0.11em solid #fff;border-radius:50%;background:#000}.rd.on{background:#36e05a}.rd.bl{background:#fff}
#teclas{flex:1;display:grid;grid-template-columns:repeat(6,minmax(0,1fr)) 18px repeat(4,minmax(0,1fr));grid-template-rows:0.5fr 0.5fr repeat(5,1fr);gap:7px}
.k{position:relative;color:#ece6cf;border-radius:6px;display:flex;align-items:center;justify-content:center;text-align:center;
 font-family:"Arial Narrow","Roboto Condensed","sans-serif-condensed",Arial,sans-serif;font-weight:bold;font-size:16px;line-height:1.05;letter-spacing:.3px;
 background:linear-gradient(#3b3f42,#232628 55%,#17191b);border:1px solid #0b0c0d;
 box-shadow:inset 0 1px 0 rgba(255,255,255,.22),inset 0 -2px 2px rgba(0,0,0,.6),0 0 0 3px rgba(20,22,24,.55),0 3px 4px rgba(0,0,0,.55);
 text-shadow:0 0 3px rgba(255,240,190,.35)}
.k.l{font-size:25px;font-weight:normal}
.k.al{width:84%;height:auto;aspect-ratio:1/1;max-height:84%;justify-self:center;align-self:center;border-radius:4px}
.cj{border:2px solid #ece6cf;padding:1px 4px;border-radius:2px;line-height:1.05}
.k.al .cj{padding:0 5px}
.k.fn{height:100%;max-height:46px;align-self:center;font-size:14px;border-radius:4px;font-weight:normal}
.k.on{filter:brightness(1.8);transform:translateY(1px)}
.k.num{border-radius:50%;width:86%;height:auto;aspect-ratio:1/1;max-height:86%;justify-self:center;align-self:center;
 background:radial-gradient(circle at 40% 32%,#4a4e51,#25282a 55%,#141617);box-shadow:inset 0 1px 1px rgba(255,255,255,.25),0 0 0 3px rgba(20,22,24,.55),0 3px 4px rgba(0,0,0,.6)}
.knob{grid-column:span 2;justify-self:center;align-self:center;width:62px;height:62px;border-radius:50%;pointer-events:none;background:radial-gradient(circle at 45% 38%,#3a3e41,#16181a 60%,#050606);box-shadow:0 0 0 5px #2a2d30,0 0 0 7px rgba(255,255,255,.18),0 4px 8px rgba(0,0,0,.7),inset 0 2px 3px rgba(255,255,255,.15)}
.k.bd{background:linear-gradient(#202325,#101213);box-shadow:0 0 0 3px #0d0f10,0 0 0 5px rgba(255,255,255,.12)}
.lsk{height:30px;margin:0;font-size:0;border-radius:3px}.lsk:before{content:"";position:absolute;left:9px;right:9px;top:50%;height:3px;margin-top:-1.5px;background:#ece6cf;border-radius:1px;box-shadow:0 0 3px rgba(255,240,190,.5)}
#izq .lsk:after,#der .lsk:after{content:"";position:absolute;top:50%;width:14px;height:3px;margin-top:-1.5px;background:#d8d3bd;opacity:.85}#izq .lsk:after{right:-12px}#der .lsk:after{left:-12px}
#estado{position:fixed;right:6px;top:2px;color:#f55;font-size:14px}
</style></head><body><div id="cdu"><div class="tor a"></div><div class="tor b"></div><div class="tor c"></div><div class="tor d"></div>
<div id="arriba"><div class="lados" id="izq"></div><div id="pant"></div><div class="lados" id="der"></div></div>
<div id="teclas"></div></div><div id="estado"></div>
<script>
const COL={'0':'#ffffff','1':'#3fd6ff','2':'#36e05a','3':'#ffb030','4':'#ff4040','5':'#ffffff','6':'#ffffff','7':'#9a9a9a','8':'#ffffff','9':'#ffffff'};
const SIM={'$':'\u25C4','v':'\u25BA','\\':'\u25BA','b':'\u25C4','@':'|','?':'\u25A1','d':'\u00B0','n':'T','p':'RAD1','o':'RAD0','r':'RAD2'};
const pant=document.getElementById('pant'),cdu=document.getElementById('cdu');
const FILAS=14,COLS=24;let celdas=[],antes=[];
for(let i=0;i<FILAS*COLS;i++){const d=document.createElement('div');d.className='c';pant.appendChild(d);celdas.push(d);antes.push('')}
[['h r1','6','1 / 25'],['h r1','10','1 / 25'],['v r1','2 / 10','13']].forEach(([c,r,k])=>{const d=document.createElement('div');d.className='ln '+c;d.style.gridRow=r;d.style.gridColumn=k;pant.appendChild(d)});
function ajustar(){const h=innerWidth>innerHeight*1.15;document.body.className=h?'h':'v';
 const W=h?1220:600,H=h?620:990,s=Math.min(innerWidth/W,innerHeight/H);
 cdu.style.transform='scale('+s+')';cdu.style.left=((innerWidth-W*s)/2)+'px';cdu.style.top=((innerHeight-H*s)/2)+'px';
 const w=pant.clientWidth/COLS,fh=pant.clientHeight/FILAS;document.documentElement.style.setProperty('--g',Math.min(w*1.2,fh*0.8)+'px');document.documentElement.style.setProperty('--p',Math.min(w*0.95,fh*0.64)+'px');
 ['izq','der'].forEach(l=>{const lado=document.getElementById(l);lado.style.position='relative';const rl=lado.getBoundingClientRect();
  lado.querySelectorAll('.lsk').forEach((k,n)=>{const rc=celdas[(2+n*2)*COLS].getBoundingClientRect();
   k.style.position='absolute';k.style.width='52px';k.style.top=((rc.top-rl.top)/s+rc.height/s/2-17)+'px'})});
 if(h){const rt=T.getBoundingClientRect(),G=7,y=[];document.querySelectorAll('#der .lsk').forEach((k,n)=>{const r=k.getBoundingClientRect();y.push((r.top-rt.top)/s+r.height/s/2)});
  const d=(y[5]-y[1])/4,HT=rt.height/s;let R=Math.min(d-G,2*(HT-y[5]));const arriba=y[1]-R/2-G,f=(arriba-G)/2;
  R=d-G;T.style.alignContent='start';T.style.gridTemplateRows=f+'px '+f+'px '+Array(5).fill(R+'px').join(' ')}
 else{T.style.gridTemplateRows='';T.style.alignContent=''}}
let AC=null,RUIDO=null;
function clic(){try{if(!AC){AC=new (window.AudioContext||window.webkitAudioContext)();
  const n=Math.floor(AC.sampleRate*0.03);RUIDO=AC.createBuffer(1,n,AC.sampleRate);const d=RUIDO.getChannelData(0);
  for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,6)}
 if(AC.state==='suspended')AC.resume();const t=AC.currentTime;
 const src=AC.createBufferSource();src.buffer=RUIDO;const bp=AC.createBiquadFilter();bp.type='lowpass';bp.frequency.value=600;bp.Q.value=0.7;
 const g=AC.createGain();g.gain.value=0.7;src.connect(bp);bp.connect(g);g.connect(AC.destination);src.start(t);
 const o=AC.createOscillator();o.type='sine';o.frequency.setValueAtTime(130,t);o.frequency.exponentialRampToValueAtTime(55,t+0.05);
 const g2=AC.createGain();g2.gain.setValueAtTime(0.6,t);g2.gain.exponentialRampToValueAtTime(0.001,t+0.07);o.connect(g2);g2.connect(AC.destination);o.start(t);o.stop(t+0.08)}catch(e){}}
function enviar(c,el){clic();if(el){el.classList.add('on');setTimeout(()=>el.classList.remove('on'),150)}fetch('/cmd?c='+encodeURIComponent(c)).catch(()=>{})}
function tecla(cont,txt,cmd,cls){const d=document.createElement('div');d.className='k '+(cls||'');d.innerHTML=txt;d.addEventListener('pointerdown',e=>{e.preventDefault();enviar(cmd,d)});cont.appendChild(d);return d}
['izq','der'].forEach((lado,i)=>{const cont=document.getElementById(lado);for(let n=1;n<=6;n++){tecla(cont,'&#8212;',(i?'RSK':'LSK')+n,'lsk')}});
const T=document.getElementById('teclas');
const filas=[
 [['PERF','Key_PERF','fn'],['NAV','Key_NAV','fn'],['<span class=cj>PREV PAGE</span>','Key_PREV','fn'],['FPL','Key_FPL','fn'],['PROG','Key_PROG','fn'],['RTE','Key_RTE','fn'],['CB','Key_CB','fn'],['BRT','TP/E195/cdu1_brt','fn bd'],['',null],['',null]],
 [['MENU','Key_MENU','fn'],['DLK','Key_DLK','fn'],['<span class=cj>NEXT PAGE</span>','Key_NEXT','fn'],['',null],['TRS','Key_TRS','fn'],['RADIO','Key_RADIO','fn'],['',null],['DIM','TP/E195/cdu1_dim','fn bd'],['',null],['',null]],
 [['A','Key_A','l al'],['B','Key_B','l al'],['C','Key_C','l al'],['D','Key_D','l al'],['<span class=cj>E</span>','Key_E','l al'],['F','Key_F','l al'],['',null],['',null],['','KNOB']],
 [['G','Key_G','l al'],['H','Key_H','l al'],['I','Key_I','l al'],['J','Key_J','l al'],['K','Key_K','l al'],['L','Key_L','l al'],['1','Key_1','l num'],['2','Key_2','l num'],['3','Key_3','l num'],['+/-','Key_PlusMinus','num']],
 [['M','Key_M','l al'],['<span class=cj>N</span>','Key_N','l al'],['O','Key_O','l al'],['P','Key_P','l al'],['Q','Key_Q','l al'],['R','Key_R','l al'],['4','Key_4','l num'],['5','Key_5','l num'],['6','Key_6','l num'],['/','Key_Slash_Command','l num']],
 [['',null],['<span class=cj>S</span>','Key_S','l al'],['T','Key_T','l al'],['U','Key_U','l al'],['V','Key_V','l al'],['<span class=cj>W</span>','Key_W','l al'],['7','Key_7','l num'],['8','Key_8','l num'],['9','Key_9','l num'],['',null]],
 [['',null],['X','Key_X','l al'],['Y','Key_Y','l al'],['Z','Key_Z','l al'],['DEL','Key_DEL','al'],['CLR','Key_CLR','al'],['SP','Key_Space','num'],['0','Key_0','l num'],['.','Key_Decimal','l num'],['',null]]];
filas.forEach(f=>f.forEach(([t,c,cl],j)=>{if(j===6)T.appendChild(document.createElement('div'));if(c==='KNOB'){const d=document.createElement('div');d.className='knob';T.appendChild(d)}else if(c)tecla(T,t,c,cl);else T.appendChild(document.createElement('div'))}));
function pinta(d){const nuevo=new Array(FILAS*COLS).fill(null);let cuenta=parseInt(d.valores[72],10);if(!(cuenta>0))cuenta=70;
 d.valores.forEach((v,i)=>{if(i>=70||i>=cuenta||v.length<7)return;const f=parseInt(v.substr(0,2),10)-1,c=parseInt(v.substr(2,2),10)-1;let ini=4;
  if(v[4]!=='1'&&v[4]!=='2'&&/^[0-9]{4}$/.test(v.substr(4,4)))ini=6;
  const t=v[ini],col=v[ini+1];
  const txt=v.substr(ini+2).replace(/[\x00-\x1f]/g,'');for(let k=0;k<txt.length;k++){const x=c+k;if(f<0||f>=FILAS||x<0||x>=COLS)continue;
   let ch=txt[k];if(ch===' ')continue;if(SIM[ch]!==undefined)ch=SIM[ch];nuevo[f*COLS+x]=[ch,COL[col]||'#fff',t=='2'||txt[k]==='n']}});
 const sp=(d.valores[70]||'').replace(/^\|/,'').replace(/[\x00-\x1f]/g,'');for(let k=0;k<COLS&&k<sp.length;k++){let ch=sp[k];if(ch===' ')continue;if(SIM[ch]!==undefined)ch=SIM[ch];nuevo[13*COLS+k]=[ch,'#fff',false]}
 const nmsg=parseInt(d.valores[73],10);const msg=(d.valores[71]||'').replace(/\s+$/,'');if(nmsg>0&&msg.trim()){for(let k=0;k<msg.length&&k<COLS;k++)nuevo[13*COLS+k]=[msg[k],'#ffb030',false]}
 const pw=parseFloat(d.valores[74]);if(isFinite(pw)&&pw<=0){nuevo.fill(null);const tx='FMS POWER: OFF';for(let k=0;k<tx.length;k++)if(tx[k]!==' ')nuevo[2*COLS+2+k]=[tx[k],'#ff2020',false]}
 const t0=nuevo.slice(0,COLS).map(n=>n?n[0]:' ').join('');pant.classList.toggle('radio1',/RADIO/.test(t0)&&/[12]\/2/.test(t0));
 for(let i=0;i<nuevo.length;i++){const n=nuevo[i],clave=n?n.join('|'):'';if(clave===antes[i])continue;antes[i]=clave;const e=celdas[i];
  if(!n){e.textContent='';continue}if(n[0]==='RAD1'||n[0]==='RAD0'||n[0]==='RAD2')e.innerHTML='<span class="rd'+(n[0]==='RAD1'?' on':n[0]==='RAD2'?' bl':'')+'"></span>';else if(n[0]==='\u25A1')e.innerHTML='<span class="cx"></span>';else e.textContent=n[0];e.style.color=n[1];e.className=n[2]?'c p':'c'}}
let fallos=0,ver=-1;
async function bucle(){let espera=0;try{const r=await fetch('/datos?n='+ver,{cache:'no-store'});const d=await r.json();if(d.n!==ver){ver=d.n;pinta(d)}fallos=0;document.getElementById('estado').textContent=''}
 catch(e){fallos++;espera=1000;if(fallos>2)document.getElementById('estado').textContent='sin conexión con X-Plane'}
 setTimeout(bucle,espera)}
window.addEventListener('resize',ajustar);ajustar();setTimeout(ajustar,100);bucle();
</script></body></html>
"""

class Manejador(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a):
        pass
    def do_GET(self):
        if self.path.startswith("/cmd"):
            c = parse_qs(urlparse(self.path).query).get("c", [""])[0]
            if c.replace("_", "").isalnum() and len(c) < 40:
                COLA.put(PREFIJO + c)
            elif c in ("TP/E195/cdu1_brt", "TP/E195/cdu1_dim"):
                COLA.put(c)
            cuerpo, tipo = b"ok", "text/plain"
        elif self.path.startswith("/datos"):
            try:
                n = int(parse_qs(urlparse(self.path).query).get("n", ["-1"])[0])
            except ValueError:
                n = -1
            with CAMBIO:
                if n == DATOS["n"]:
                    CAMBIO.wait_for(lambda: DATOS["n"] != n, timeout=5)
                d = dict(DATOS)
            cuerpo = json.dumps(d, ensure_ascii=False).encode("utf-8")
            tipo = "application/json; charset=utf-8"
        else:
            cuerpo = PAGINA.encode("utf-8")
            tipo = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

class PythonInterface:
    def __init__(self):
        self.refs = []
        self.bucle = None
        self.servidor = None
        self.hilo = None
        self.accesos = []
        self.cuenta_ip = 0

    def octeto(self, n):
        try:
            return int(DATOS["ip"].split(".")[n])
        except Exception:
            return 0

    def XPluginStart(self):
        return "TP E195 CDU web", "tp.e195.webcdu", "CDU 1 del E-195 en una pagina web para el WebView de Touch Portal (puerto 8195)"

    def XPluginEnable(self):
        try:
            DATOS["ip"] = mi_ip()
            self.servidor = ThreadingHTTPServer(("0.0.0.0", PUERTO), Manejador)
            self.hilo = threading.Thread(target=self.servidor.serve_forever, daemon=True)
            self.hilo.start()
            for n in range(4):
                self.accesos.append(xp.registerDataAccessor("TP/E195/ip%d" % (n + 1), dataType=xp.Type_Int, writable=0,
                                                            readInt=self.octeto, readRefCon=n))
            self.bucle = xp.createFlightLoop(self.leer)
            xp.scheduleFlightLoop(self.bucle, 1.0, 1)
            log(f"v{VERSION}: activo. Página: http://{DATOS['ip']}:{PUERTO}/")
            return 1
        except Exception as e:
            log(f"ERROR al activar: {e!r}")
            return 0

    def XPluginDisable(self):
        try:
            for a in self.accesos:
                xp.unregisterDataAccessor(a)
            self.accesos = []
            if self.bucle:
                xp.destroyFlightLoop(self.bucle)
                self.bucle = None
            if self.servidor:
                threading.Thread(target=self.servidor.shutdown, daemon=True).start()
                self.servidor.server_close()
                self.servidor = None
        except Exception as e:
            log(f"ERROR al desactivar: {e!r}")
        log("desactivado")

    def XPluginStop(self):
        pass

    def XPluginReceiveMessage(self, inFromWho, inMessage, inParam):
        pass

    def buscar(self):
        self.refs = []
        for n in NOMBRES:
            r = xp.findDataRef(n)
            self.refs.append((r, xp.getDataRefTypes(r) if r is not None else 0))
        encontrados = sum(1 for r, t in self.refs if r is not None)
        log(f"encontrados {encontrados} de {len(NOMBRES)} datos del CDU 1")

    def valor(self, r, t):
        if r is None:
            return "(no existe)", "-"
        if t & xp.Type_Data:
            try:
                return xp.getDatas(r).split("\0")[0], "texto"
            except Exception:
                n = xp.getDatab(r, None, 0, 0)
                if n <= 0:
                    return "", "bytes"
                buf = []
                xp.getDatab(r, buf, 0, n)
                return bytes(b & 255 for b in buf).split(b"\0")[0].decode("latin-1"), "bytes"
        if t & xp.Type_Int:
            return str(xp.getDatai(r)), "int"
        if t & xp.Type_Float:
            return repr(xp.getDataf(r)), "float"
        if t & xp.Type_Double:
            return repr(xp.getDatad(r)), "double"
        return "(tipo %d)" % t, str(t)

    def mandar(self):
        while True:
            try:
                c = COLA.get_nowait()
            except queue.Empty:
                return
            try:
                ref = xp.findCommand(c)
                if ref is None:
                    log(f"no existe el comando {c}")
                else:
                    xp.commandOnce(ref)
            except Exception as e:
                log(f"ERROR al mandar {c}: {e!r}")

    def leer(self, desde, transcurrido, contador, refcon):
        try:
            self.cuenta_ip += 1
            if self.cuenta_ip >= 600:
                self.cuenta_ip = 0
                ip = mi_ip()
                if ip != "?" and ip != DATOS["ip"]:
                    log(f"la IP del PC ha cambiado: {DATOS['ip']} -> {ip}")
                    DATOS["ip"] = ip
            self.mandar()
            if not self.refs or all(r is None for r, t in self.refs):
                self.buscar()
            vals, tipos = [], []
            for r, t in self.refs:
                v, ti = self.valor(r, t)
                vals.append(v)
                tipos.append(ti)
            if len(vals) > 74 and (len(DATOS["valores"]) <= 74 or vals[74] != DATOS["valores"][74]):
                log(f"power_stat = {vals[74]}")
            if vals == DATOS["valores"]:
                return -1
            with CAMBIO:
                DATOS["valores"] = vals
                DATOS["tipos"] = tipos
                DATOS["n"] += 1
                CAMBIO.notify_all()
        except Exception as e:
            log(f"ERROR al leer: {e!r}")
            return 5.0
        return -1
'''))

# ---------------------------------- PARTE: efb ----------------------------------
# Esta parte del script sirve en el puerto 8196 la página web del EFB (carga y combustible, cálculos de despegue y aterrizaje con las tablas del propio avión, calzos, fundas de motor y listas de chequeo), con teclado en pantalla.
PARTES.append(("efb", r'''import os, re, time, json, socket, threading, queue
from urllib.parse import urlparse, parse_qs
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import xp

VERSION = "0.6 (09-dic-2026, lectura rápida de aeropuertos)"
PUERTO = 8196
LOG = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_efb_log.txt")

def log(t):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + t + "\n")
    except Exception:
        pass

LEER = {
    "bruto": ["sim/flightmodel/weight/m_total"],
    "pago": ["sim/flightmodel/weight/m_fixed"],
    "comb": ["sim/flightmodel/weight/m_fuel_total"],
    "vacio": ["sim/aircraft/weight/acf_m_empty"],
    "cgref": ["sim/flightmodel/misc/cgz_ref_to_default"],
    "suelo": ["sim/flightmodel/failures/onground_any"],
    "gs": ["sim/flightmodel/position/groundspeed"],
    "elev": ["sim/flightmodel/position/elevation"],
    "rumbo": ["sim/flightmodel/position/mag_psi"],
    "oat": ["sim/cockpit2/temperature/outside_air_temp_degc", "sim/weather/temperature_ambient_c"],
    "qnh_pa": ["sim/weather/aircraft/qnh_pas"],
    "qnh_in": ["sim/weather/barometer_sealevel_inhg"],
    "vdir": ["sim/cockpit2/gauges/indicators/wind_heading_deg_mag"],
    "vvel": ["sim/cockpit2/gauges/indicators/wind_speed_kts"],
    "unidades": ["XCrafts/ERJ/weight_units"],
    "icao": ["sim/aircraft/view/acf_ICAO"],
    "zulu": ["sim/time/zulu_time_sec"],
    "local": ["sim/time/local_time_sec"],
}

TIERRA = [
    ("eq", "CALZOS Y EQUIPO DE TIERRA", ["XCrafts/ERJ/OPS/ground_equipment_toggle"], ["XCrafts/other/ground_objects"], False),
    ("cv", "FUNDAS DE MOTOR", ["XCrafts/ERJ/OPS/engine_covers_toggle"], ["XCrafts/other/engine_covers", "XCrafts/doors/ENGINE_CVRS_ON"], False),
]

FMS_TO = {"v1": "XCrafts/ERJ/FMS/ACARS_vspeed_data_V1", "vr": "XCrafts/ERJ/FMS/ACARS_vspeed_data_VR",
          "v2": "XCrafts/ERJ/FMS/ACARS_vspeed_data_V2", "vfs": "XCrafts/ERJ/FMS/ACARS_vspeed_data_takeoff_Vfs"}
FMS_TO_LISTO = "XCrafts/ERJ/FMS/ACARS_takeoff_ready"
FMS_LDG = {"vref": "XCrafts/ERJ/FMS/ACARS_vspeed_data_Vref", "vapp": "XCrafts/ERJ/FMS/ACARS_vspeed_data_Vapp",
           "vac": "XCrafts/ERJ/FMS/ACARS_vspeed_data_Vapp_climb", "vfs": "XCrafts/ERJ/FMS/ACARS_vspeed_data_landing_Vfs"}
FMS_LDG_LISTO = "XCrafts/ERJ/FMS/ACARS_landing_ready"

ESTADO = {"ip": "?", "n": 0, "sim": {}, "tierra": {}, "aviso": "", "cerca": "", "apt": ""}
CANDADO = threading.Lock()
COLA = queue.Queue()
PERF = {"icao": "", "datos": None, "error": "not loaded"}
LISTAS = {"icao": "", "datos": [], "origen": ""}

def mi_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "?"

def num(t):
    try:
        return float(t)
    except ValueError:
        return t

def leer_perf(ruta):
    p = {"conf": {}, "pax": [], "cargo": [], "fuel": [], "takeoff": {}, "vfs": [], "appr": {}, "landing": {}}
    pila = []
    actual = None
    with open(ruta, encoding="latin-1") as f:
        for linea in f:
            linea = linea.split("#")[0].strip()
            if not linea:
                continue
            t = linea.split()
            k = t[0].upper()
            if k == "CONF":
                p["conf"][t[1].upper()] = [num(x) for x in t[2:]]
            elif k == "BEGIN":
                if len(t) == 1:
                    bloque = {"cond": [], "data": []}
                    pila[-1]["blocks"].append(bloque)
                    pila.append(bloque)
                    continue
                sec = t[1].upper()
                clave = " ".join(t[2:]).upper()
                if sec == "BALANCE":
                    nuevo = {"tipo": "BALANCE"}
                elif sec == "TAKEOFF":
                    nuevo = p["takeoff"].setdefault(clave, {"corr": {}, "blocks": []})
                elif sec == "VFS":
                    nuevo = {"data": p["vfs"]}
                elif sec == "APPR":
                    nuevo = {"data": p["appr"].setdefault(clave, [])}
                elif sec == "LANDING":
                    nuevo = p["landing"].setdefault(clave, {"corr": {}, "data": []})
                else:
                    nuevo = {"data": []}
                pila.append(nuevo)
            elif k == "END":
                if pila:
                    pila.pop()
            elif k == "PAX":
                p["pax"].append([t[1], num(t[2]), num(t[3])])
            elif k == "CARGO":
                p["cargo"].append([t[1]] + [num(x) for x in t[2:]])
            elif k == "FUEL":
                p["fuel"].append([t[1]] + [num(x) for x in t[2:]])
            elif k == "CORR" and pila:
                pila[-1].setdefault("corr", {})[t[1].upper()] = num(t[2])
            elif k == "COND" and pila:
                pila[-1].setdefault("cond", []).append([num(x) for x in t[1:]])
            elif k == "DATA" and pila:
                pila[-1].setdefault("data", []).append([num(x) for x in t[1:]])
    return p

def leer_listas(ruta):
    listas = []
    with open(ruta, encoding="utf-8", errors="replace") as f:
        for linea in f:
            l = linea.strip()
            if not l or l.startswith("!"):
                continue
            if l.startswith("#"):
                listas.append({"nombre": l[1:].strip(), "items": []})
                continue
            if not listas:
                continue
            if l.startswith("--"):
                listas[-1]["items"].append({"sep": l[2:].strip()})
            elif l.startswith("$"):
                listas[-1]["items"].append({"blanco": True})
            elif ":" in l:
                a, b = l.split(":", 1)
                listas[-1]["items"].append({"p": a.strip(), "r": b.strip()})
            else:
                listas[-1]["items"].append({"p": l, "r": ""})
    return listas

APT = {"listo": False, "indice": {}, "estado": "sin empezar", "raiz": ""}
CACHE_APT = os.path.join(os.environ.get("APPDATA", "."), "TouchPortal", "E195_efb_aeropuertos.json")
MAGVAR = queue.Queue()

def archivos_apt(raiz):
    lista = []
    cs = os.path.join(raiz, "Custom Scenery")
    glob_apt = os.path.join(raiz, "Global Scenery", "Global Airports", "Earth nav data", "apt.dat")
    puesto_global = False
    try:
        with open(os.path.join(cs, "scenery_packs.ini"), encoding="utf-8", errors="replace") as f:
            for l in f:
                l = l.strip()
                if not l.startswith("SCENERY_PACK ") and not l.startswith("SCENERY_PACK_DISABLED "):
                    continue
                if l.startswith("SCENERY_PACK_DISABLED "):
                    continue
                pack = l.split(" ", 1)[1].strip()
                if "*GLOBAL_AIRPORTS*" in pack:
                    lista.append(glob_apt)
                    puesto_global = True
                    continue
                ruta = pack if os.path.isabs(pack) else os.path.join(raiz, pack)
                a = os.path.join(ruta, "Earth nav data", "apt.dat")
                if os.path.exists(a):
                    lista.append(a)
    except Exception:
        pass
    if not puesto_global:
        lista.append(glob_apt)
    return [a for a in lista if os.path.exists(a)]

def indexar(raiz):
    try:
        archivos = archivos_apt(raiz)
        firma = [[a, os.path.getsize(a), int(os.path.getmtime(a))] for a in archivos]
        try:
            with open(CACHE_APT, encoding="utf-8") as f:
                c = json.load(f)
            if c.get("firma") == firma:
                APT["indice"] = {k: tuple(v) for k, v in c["indice"].items()}
                APT["listo"] = True
                APT["estado"] = f"{len(APT['indice'])} airports (saved index)"
                log("aeropuertos: " + APT["estado"])
                return
        except Exception:
            pass
        APT["estado"] = "reading X-Plane airports..."
        t0 = time.time()
        indice = {}
        rx = re.compile(rb"^(?:1|16|17)[ \t]+\S+[ \t]+\S+[ \t]+\S+[ \t]+(\S+)|^1302[ \t]+icao_code[ \t]+(\S+)", re.M)
        for na, a in enumerate(archivos):
            propio = {}
            total = max(1, os.path.getsize(a))
            with open(a, "rb") as f:
                base, resto, actual = 0, b"", None
                while True:
                    trozo = f.read(1 << 24)
                    if not trozo and not resto:
                        break
                    datos = resto + trozo
                    corte = datos.rfind(b"\n") + 1 if trozo else len(datos)
                    bloque, resto = datos[:corte], datos[corte:]
                    for m in rx.finditer(bloque):
                        if m.group(1):
                            actual = base + m.start()
                            propio.setdefault(m.group(1).decode("latin-1").upper(), actual)
                        elif actual is not None:
                            propio.setdefault(m.group(2).decode("latin-1").upper(), actual)
                    base += len(bloque)
                    APT["estado"] = f"reading X-Plane airports... {100 * base // total} %" + (f" (file {na + 1} of {len(archivos)})" if len(archivos) > 1 else "")
                    if not trozo:
                        break
            for k, v in propio.items():
                indice.setdefault(k, (na, v))
        APT["indice"] = {k: (archivos[na], v) for k, (na, v) in indice.items()}
        APT["listo"] = True
        APT["estado"] = f"{len(indice)} airports ({time.time() - t0:.0f} s)"
        log("aeropuertos: " + APT["estado"] + " de " + ", ".join(archivos))
        try:
            with open(CACHE_APT, "w", encoding="utf-8") as f:
                json.dump({"firma": firma, "indice": APT["indice"]}, f)
        except Exception as e:
            log(f"no se pudo guardar el índice de aeropuertos: {e!r}")
    except Exception as e:
        APT["estado"] = "could not read the airports"
        log(f"ERROR al indexar aeropuertos: {e!r}")

def rumbo(la1, lo1, la2, lo2):
    import math
    f1, f2, dl = math.radians(la1), math.radians(la2), math.radians(lo2 - lo1)
    y = math.sin(dl) * math.cos(f2)
    x = math.cos(f1) * math.sin(f2) - math.sin(f1) * math.cos(f2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360

def distancia(la1, lo1, la2, lo2):
    import math
    f1, f2 = math.radians(la1), math.radians(la2)
    a = math.sin((f2 - f1) / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 6371008.8 * 2 * math.asin(math.sqrt(a))

SUPERFICIE = {1: "asphalt", 2: "concrete", 3: "grass", 4: "dirt", 5: "gravel", 12: "dry lakebed", 13: "water", 14: "snow", 15: "transparent"}

def aeropuerto(icao):
    icao = icao.strip().upper()
    if not APT["listo"]:
        return {"error": APT["estado"]}
    if icao not in APT["indice"]:
        return {"error": f"{icao} not found"}
    archivo, pos = APT["indice"][icao]
    ap = {"icao": icao, "nombre": "", "elev": None, "pistas": []}
    with open(archivo, "rb") as f:
        f.seek(pos)
        primera = True
        for linea in f:
            t = linea.decode("latin-1").split()
            if not t:
                continue
            if t[0] in ("1", "16", "17", "99"):
                if not primera:
                    break
                primera = False
                ap["elev"] = float(t[1])
                ap["nombre"] = " ".join(t[5:])
            elif t[0] == "100" and len(t) >= 26:
                ancho, sup = float(t[1]), int(float(t[2]))
                e1 = (t[8], float(t[9]), float(t[10]), float(t[11]))
                e2 = (t[17], float(t[18]), float(t[19]), float(t[20]))
                largo = distancia(e1[1], e1[2], e2[1], e2[2])
                for a, b in ((e1, e2), (e2, e1)):
                    ap["pistas"].append({"id": a[0], "rumbo_v": round(rumbo(a[1], a[2], b[1], b[2]), 1),
                                         "largo": round(largo), "tora": round(largo), "lda": round(largo - a[3]),
                                         "ancho": round(ancho), "sup": SUPERFICIE.get(sup, str(sup)),
                                         "lat": a[1], "lon": a[2]})
    if ap["pistas"]:
        p = {"lat": ap["pistas"][0]["lat"], "lon": ap["pistas"][0]["lon"], "mv": None, "ev": threading.Event()}
        MAGVAR.put(p)
        p["ev"].wait(2.0)
        for r in ap["pistas"]:
            r["rumbo_m"] = round((r["rumbo_v"] - p["mv"]) % 360, 0) if p["mv"] is not None else None
            del r["lat"], r["lon"]
        ap["magvar"] = p["mv"]
    ap["pistas"].sort(key=lambda r: r["id"])
    return ap

def id_simbrief_xcrafts():
    try:
        with open(os.path.join(APT["raiz"], "Output", "preferences", "xc-efb.cfg"), encoding="utf-8") as f:
            for l in f:
                if l.strip().startswith("simbrief/pilot_id"):
                    return l.split("=", 1)[1].strip()
    except Exception:
        pass
    return ""

def simbrief(ident):
    import urllib.request, urllib.parse
    ident = (ident or "").strip() or id_simbrief_xcrafts()
    if not ident:
        return {"error": "no SimBrief ID (enter it here or in the aircraft EFB)"}
    campo = "userid" if ident.isdigit() else "username"
    url = "https://www.simbrief.com/api/xml.fetcher.php?" + urllib.parse.urlencode({campo: ident, "json": "1"})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "TP-E195-EFB"}), timeout=20) as r:
            d = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        log(f"SimBrief: error de red {e!r}")
        return {"error": "could not connect to SimBrief"}
    fetch = d.get("fetch", {})
    if str(fetch.get("status", "")).lower() not in ("success", ""):
        return {"error": "SimBrief: " + str(fetch.get("status"))}
    w, fu, pa = d.get("weights", {}), d.get("fuel", {}), d.get("params", {})
    k = 0.45359237 if str(pa.get("units", "kgs")).lower().startswith("lb") else 1.0
    def kg(x):
        try:
            return round(float(x) * k)
        except (TypeError, ValueError):
            return None
    o, de, ge = d.get("origin", {}), d.get("destination", {}), d.get("general", {})
    res = {"zfw": kg(w.get("est_zfw")), "tow": kg(w.get("est_tow")), "ldw": kg(w.get("est_ldw")),
           "rampa": kg(fu.get("plan_ramp")), "despegue": kg(fu.get("plan_takeoff")),
           "pax": w.get("pax_count"), "carga": kg(w.get("cargo")),
           "salida": o.get("icao_code", ""), "pista_salida": o.get("plan_rwy", ""),
           "llegada": de.get("icao_code", ""), "pista_llegada": de.get("plan_rwy", ""),
           "vuelo": (str(ge.get("icao_airline", "")) + str(ge.get("flight_number", ""))).strip(),
           "avion": d.get("aircraft", {}).get("icaocode", ""), "fecha": pa.get("time_generated", "")}
    log(f"SimBrief: {res['salida']}-{res['llegada']} ZFW {res['zfw']} combustible {res['rampa']} ({res['avion']})")
    return res

def ultimo_fms():
    import glob
    d = os.path.join(APT["raiz"], "Output", "FMS plans")
    planes = glob.glob(os.path.join(d, "*.fms"))
    if not planes:
        return {"error": "no .fms plans in Output/FMS plans"}
    f = max(planes, key=os.path.getmtime)
    res = {"archivo": os.path.basename(f), "fecha": time.strftime("%d-%m %H:%M", time.localtime(os.path.getmtime(f))),
           "salida": "", "llegada": "", "pista_salida": "", "pista_llegada": ""}
    with open(f, encoding="latin-1") as h:
        for l in h:
            t = l.split()
            if len(t) < 2:
                continue
            k, v = t[0].upper(), t[1].upper()
            if k in ("ADEP", "DEP"):
                res["salida"] = v
            elif k in ("ADES", "DES"):
                res["llegada"] = v
            elif k == "DEPRWY":
                res["pista_salida"] = v[2:] if v.startswith("RW") else v
            elif k == "DESRWY":
                res["pista_llegada"] = v[2:] if v.startswith("RW") else v
    log(f"plan .fms: {res['archivo']} {res['salida']}-{res['llegada']}")
    return res

class Manejador(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def responder(self, cuerpo, tipo="application/json; charset=utf-8"):
        if isinstance(cuerpo, (dict, list)):
            cuerpo = json.dumps(cuerpo, ensure_ascii=False)
        if isinstance(cuerpo, str):
            cuerpo = cuerpo.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/estado":
            with CANDADO:
                self.responder(dict(ESTADO))
        elif u.path == "/perf":
            self.responder({"icao": PERF["icao"], "error": PERF["error"], "datos": PERF["datos"]})
        elif u.path == "/listas":
            self.responder({"icao": LISTAS["icao"], "origen": LISTAS["origen"], "listas": LISTAS["datos"]})
        elif u.path == "/simbrief":
            self.responder(simbrief(q.get("id", "")))
        elif u.path == "/plan":
            self.responder(ultimo_fms())
        elif u.path == "/aeropuerto":
            try:
                self.responder(aeropuerto(q.get("icao", "")))
            except Exception as e:
                log(f"ERROR con el aeropuerto {q.get('icao')}: {e!r}")
                self.responder({"error": "error reading the airport"})
        elif u.path in ("/tierra", "/cargar", "/fms"):
            COLA.put((u.path[1:], q))
            self.responder({"ok": True})
        else:
            self.responder(PAGINA, "text/html; charset=utf-8")

class PythonInterface:
    def __init__(self):
        self.servidor = None
        self.bucle = None
        self.refs = {}
        self.tierra = {}
        self.cuenta = 0
        self.aviso_faltan = ""

    def XPluginStart(self):
        return "TP E195 EFB web", "tp.e195.efbweb", "EFB del E-195 en una pagina web para el WebView de Touch Portal (puerto 8196)"

    def XPluginEnable(self):
        try:
            ESTADO["ip"] = mi_ip()
            APT["raiz"] = xp.getSystemPath()
            threading.Thread(target=indexar, args=(APT["raiz"],), daemon=True).start()
            self.servidor = ThreadingHTTPServer(("0.0.0.0", PUERTO), Manejador)
            threading.Thread(target=self.servidor.serve_forever, daemon=True).start()
            self.bucle = xp.createFlightLoop(self.paso)
            xp.scheduleFlightLoop(self.bucle, 1.0, 1)
            log(f"v{VERSION}: activo. Página: http://{ESTADO['ip']}:{PUERTO}/")
            return 1
        except Exception as e:
            log(f"ERROR al activar: {e!r}")
            return 0

    def XPluginDisable(self):
        try:
            if self.bucle:
                xp.destroyFlightLoop(self.bucle)
                self.bucle = None
            if self.servidor:
                threading.Thread(target=self.servidor.shutdown, daemon=True).start()
                self.servidor.server_close()
                self.servidor = None
        except Exception as e:
            log(f"ERROR al desactivar: {e!r}")
        log("desactivado")

    def XPluginStop(self):
        pass

    def XPluginReceiveMessage(self, inFromWho, inMessage, inParam):
        if inMessage == xp.MSG_PLANE_LOADED and inParam == 0:
            self.refs = {}
            self.tierra = {}
            PERF["icao"] = ""
            LISTAS["icao"] = ""

    def buscar(self):
        faltan = []
        for corto, nombres in LEER.items():
            if self.refs.get(corto) is not None:
                continue
            ref = None
            for n in nombres:
                ref = xp.findDataRef(n)
                if ref is not None:
                    break
            self.refs[corto] = ref
            if ref is None:
                faltan.append(corto)
        for ident, texto, cmds, datos, inv in TIERRA:
            if ident in self.tierra and (self.tierra[ident][0] is not None or self.tierra[ident][1] is not None):
                continue
            cmd = next((c for c in (xp.findCommand(n) for n in cmds) if c is not None), None)
            dref, nombre_dato = None, ""
            for n in datos:
                dref = xp.findDataRef(n)
                if dref is not None:
                    nombre_dato = n
                    break
            self.tierra[ident] = (cmd, dref, xp.getDataRefTypes(dref) if dref is not None else 0, inv)
            if cmd is None and dref is None:
                faltan.append("tierra:" + ident)
        texto = ", ".join(faltan)
        if texto != self.aviso_faltan:
            self.aviso_faltan = texto
            log("faltan en el sim: " + (texto or "nada (están todos)"))

    def leer_ref(self, ref, i=0):
        t = xp.getDataRefTypes(ref)
        if t & xp.Type_Data:
            return xp.getDatas(ref).split("\0")[0]
        if t & xp.Type_Float:
            return xp.getDataf(ref)
        if t & xp.Type_Int:
            return xp.getDatai(ref)
        if t & xp.Type_Double:
            return xp.getDatad(ref)
        if t & xp.Type_FloatArray:
            v = []
            xp.getDatavf(ref, v, i, 1)
            return v[0] if v else None
        if t & xp.Type_IntArray:
            v = []
            xp.getDatavi(ref, v, i, 1)
            return v[0] if v else None
        return None

    def escribir(self, nombre, valor):
        ref = xp.findDataRef(nombre)
        if ref is None:
            log(f"no existe {nombre}")
            return False
        t = xp.getDataRefTypes(ref)
        if t & xp.Type_Float:
            xp.setDataf(ref, float(valor))
        elif t & xp.Type_Int:
            xp.setDatai(ref, int(round(valor)))
        elif t & xp.Type_Double:
            xp.setDatad(ref, float(valor))
        else:
            log(f"{nombre}: tipo {t} no previsto")
            return False
        return True

    def cargar_tablas(self, icao):
        try:
            ruta_acf = xp.getNthAircraftModel(0)[1]
            if ruta_acf.lower().endswith(".acf"):
                ruta_acf = os.path.dirname(ruta_acf)
        except Exception as e:
            log(f"no sé dónde está el avión: {e!r}")
            return
        PERF["icao"] = icao
        LISTAS["icao"] = icao
        ruta = os.path.join(ruta_acf, "plugins", "efb", "data", "acf", icao + ".perf.db")
        try:
            PERF["datos"] = leer_perf(ruta)
            PERF["error"] = ""
            log(f"tablas de rendimiento leídas: {ruta}")
        except Exception as e:
            PERF["datos"] = None
            PERF["error"] = f"could not read {icao}.perf.db"
            log(f"ERROR al leer {ruta}: {e!r}")
        for ruta in (os.path.join(ruta_acf, "efb_checklists.txt"),
                     os.path.join(ruta_acf, "plugins", "efb", "data", "checklists", icao + ".txt")):
            if os.path.exists(ruta):
                try:
                    LISTAS["datos"] = leer_listas(ruta)
                    LISTAS["origen"] = os.path.basename(ruta)
                    log(f"listas leídas: {ruta} ({len(LISTAS['datos'])})")
                except Exception as e:
                    log(f"ERROR al leer {ruta}: {e!r}")
                break

    def hacer(self, que, q):
        if que == "tierra":
            ident = q.get("id", "")
            if ident not in self.tierra:
                return
            cmd, dref, t, inv = self.tierra[ident]
            if cmd is not None:
                xp.commandOnce(cmd)
            elif dref is not None and (t & (xp.Type_Float | xp.Type_Int)):
                v = self.leer_ref(dref)
                nuevo = 0 if (v or 0) > 0.5 else 1
                if t & xp.Type_Float:
                    xp.setDataf(dref, float(nuevo))
                else:
                    xp.setDatai(dref, nuevo)
            else:
                log(f"tierra {ident}: no hay comando ni dato para cambiarlo")
        elif que == "cargar":
            suelo = self.refs.get("suelo")
            if suelo is not None and not xp.getDatai(suelo):
                ESTADO["aviso"] = "The aircraft can only be loaded on the ground"
                return
            try:
                pago, cg = float(q["pago"]), float(q["cg"])
                izq, der = float(q["izq"]), float(q["der"])
            except (KeyError, ValueError):
                return
            ok = self.escribir("sim/flightmodel/weight/m_fixed", max(0.0, pago))
            ref = xp.findDataRef("sim/flightmodel/weight/m_fuel")
            if ref is not None:
                xp.setDatavf(ref, [max(0.0, izq), max(0.0, der)], 0, 2)
            ok = self.escribir("sim/flightmodel/misc/cgz_ref_to_default", cg) and ok
            ESTADO["aviso"] = "PLANE LOADED" if ok else "Could not load everything (see the log)"
            log(f"cargar: pago {pago:.0f} kg, combustible {izq:.0f}+{der:.0f} kg, cg ref {cg:+.3f} m")
        elif que == "fms":
            modo = q.get("modo")
            tabla, listo = (FMS_TO, FMS_TO_LISTO) if modo == "to" else (FMS_LDG, FMS_LDG_LISTO) if modo == "ldg" else (None, None)
            if not tabla:
                return
            hechos = []
            for k, nombre in tabla.items():
                try:
                    if k in q and self.escribir(nombre, float(q[k])):
                        hechos.append(f"{k}={q[k]}")
                except ValueError:
                    pass
            self.escribir(listo, 1)
            ESTADO["aviso"] = "SPEEDS SENT TO FMS" if hechos else "The FMS did not accept the speeds"
            log(f"FMS {modo}: " + ", ".join(hechos))

    def aeropuerto_cercano(self):
        try:
            la, lo = xp.findDataRef("sim/flightmodel/position/latitude"), xp.findDataRef("sim/flightmodel/position/longitude")
            ref = xp.findNavAid(None, None, xp.getDatad(la), xp.getDatad(lo), None, xp.Nav_Airport)
            if ref is not None and ref != xp.NAV_NOT_FOUND:
                ESTADO["cerca"] = xp.getNavAidInfo(ref).navAidID
        except Exception as e:
            if not getattr(self, "aviso_cerca", False):
                self.aviso_cerca = True
                log(f"no sé el aeropuerto más cercano: {e!r}")

    def paso(self, desde, transcurrido, contador, refcon):
        try:
            self.cuenta += 1
            if self.cuenta % 40 == 1:
                self.buscar()
                ip = mi_ip()
                if ip != "?":
                    ESTADO["ip"] = ip
            while True:
                try:
                    p = MAGVAR.get_nowait()
                except queue.Empty:
                    break
                try:
                    p["mv"] = float(xp.getMagneticVariation(p["lat"], p["lon"]))
                except Exception as e:
                    log(f"sin declinación magnética: {e!r}")
                p["ev"].set()
            if self.cuenta % 40 == 2:
                self.aeropuerto_cercano()
            while True:
                try:
                    que, q = COLA.get_nowait()
                except queue.Empty:
                    break
                try:
                    self.hacer(que, q)
                except Exception as e:
                    log(f"ERROR en {que}: {e!r}")
            sim = {}
            for corto, ref in self.refs.items():
                if ref is not None:
                    try:
                        sim[corto] = self.leer_ref(ref)
                    except Exception:
                        sim[corto] = None
            icao = (sim.get("icao") or "").strip()
            if icao and icao != PERF["icao"]:
                self.cargar_tablas(icao)
            tierra = {}
            for ident, (cmd, dref, t, inv) in self.tierra.items():
                v = None
                if dref is not None:
                    try:
                        v = float(self.leer_ref(dref) or 0)
                        if inv:
                            v = 1.0 - v
                    except Exception:
                        v = None
                tierra[ident] = {"v": v, "ok": cmd is not None or dref is not None}
            with CANDADO:
                ESTADO["sim"] = sim
                ESTADO["tierra"] = tierra
                ESTADO["apt"] = APT["estado"]
                ESTADO["n"] += 1
        except Exception as e:
            log(f"ERROR en el bucle: {e!r}")
            return 5.0
        return 0.25

PAGINA = r"""<!doctype html><html lang="zxx" translate="no" class="notranslate"><head><meta charset="utf-8">
<meta name="google" content="notranslate">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>EFB E-195</title><style>
*{box-sizing:border-box;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;background:#2b2e31;overflow:hidden;font-family:Arial,Helvetica,sans-serif;color:#fff}
#efb{position:absolute;left:0;top:0;width:1220px;height:620px;transform-origin:0 0;padding:8px;display:flex;flex-direction:column;gap:6px}
#barra{display:flex;gap:6px;height:48px;flex:0 0 48px}
.tab{flex:1;display:flex;align-items:center;justify-content:center;font-weight:bold;font-size:17px;border-radius:6px;border:2px solid #1d1f21;
 background:linear-gradient(#3d4652,#262c34);color:#dfe6ee}
.tab.sel{background:linear-gradient(#5f6b78,#3e4753);color:#fff;border-color:#8fd0ff}
#reloj{flex:0 0 170px;display:flex;flex-direction:column;justify-content:center;gap:1px;padding:0 10px;background:#1b1e21;border-radius:6px}
#reloj .h{display:flex;align-items:baseline;justify-content:space-between;font-family:Consolas,'Courier New',monospace}
#reloj .h span{font-size:12px;font-weight:bold;padding:0 4px;border-radius:3px;color:#1b1e21}
#reloj .h b{font-size:19px}
#reloj .z span{background:#e8edf2}#reloj .z b{color:#fff}
#reloj .l span{background:#ffb84a}#reloj .l b{color:#ffb84a}
#acf{display:none}
#cuerpo{flex:1;display:flex;gap:8px;min-height:0}
#pant{flex:1;background:#333333;border:4px solid #111;border-radius:8px;padding:10px 14px;overflow:hidden;position:relative}
#teclado{flex:0 0 400px;display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:54px repeat(5,1fr) 58px;gap:8px;background:#26292c;border-radius:8px;padding:8px}
body.sinteclado #teclado{display:none}
#visor{grid-column:1/5;background:#000;border:3px solid #111;border-radius:6px;display:flex;align-items:center;justify-content:space-between;padding:0 12px;
 font-family:Consolas,"Courier New",monospace;font-size:26px;color:#36e05a}
#visor span{font-family:Arial;font-size:14px;color:#9aa4ae}
.k{background:linear-gradient(#5a5f64,#3c4044);color:#eee;border:2px solid #1d1f21;border-radius:6px;display:flex;align-items:center;justify-content:center;
 font-weight:bold;font-size:18px;text-align:center;line-height:1.05}
.k.num{border-radius:50%;aspect-ratio:1/1;height:100%;justify-self:center;font-size:28px;background:radial-gradient(circle at 35% 30%,#fff3a0,#f2c200 55%,#b08a00);color:#1a1a1a;border-color:#6b5400}
.k.on{filter:brightness(1.7)}
.k.ok{grid-column:3/5;background:linear-gradient(#2f8f4a,#1d5e30);border-color:#0f3a1c}
.k.fn{font-size:15px;background:linear-gradient(#3d4652,#262c34);color:#dfe6ee}
h2{margin:0 0 8px;font-size:18px;color:#8fd0ff;font-weight:bold;letter-spacing:1px}
.hoja{display:none;height:100%}.hoja.sel{display:flex;gap:14px}
.col{flex:1;display:flex;flex-direction:column;gap:5px;min-width:0}
.fila{display:flex;align-items:center;gap:8px;min-height:34px}
.fila label{flex:0 0 132px;font-size:15px;color:#c8d0d8}
.campo{flex:1;height:34px;background:#000;border:2px solid #555;border-radius:5px;display:flex;align-items:center;padding:0 10px;
 font-family:Consolas,"Courier New",monospace;font-size:21px;color:#3fd6ff}
.campo.act{border-color:#f2c200;box-shadow:0 0 0 2px #f2c20066}
.campo.mal{color:#ff5050}
.campo i{font-style:normal;font-family:Arial;font-size:13px;color:#888;margin-left:auto}
.op{flex:1;display:flex;gap:5px;flex-wrap:wrap}.op.seis div{flex:0 0 calc(33.3% - 4px);font-size:12px}
.op div{flex:1;height:36px;display:flex;align-items:center;justify-content:center;border-radius:5px;background:#1f2225;border:2px solid #555;font-size:14px;font-weight:bold;color:#aaa}
.op div.sel{background:#1d4f7a;border-color:#8fd0ff;color:#fff}
.btn .est{font-size:12px;color:#ccc;margin-left:6px}
.btn{height:44px;display:flex;align-items:center;justify-content:center;border-radius:6px;font-weight:bold;font-size:15px;border:2px solid #1d1f21;
 background:linear-gradient(#5a5f64,#3c4044);color:#fff;flex:1;text-align:center}
.btn.az{background:linear-gradient(#2b6ea8,#1a4870)}.btn.ve{background:linear-gradient(#2f8f4a,#1d5e30)}
.btns{display:flex;gap:8px;margin-top:4px}.btns.vert{flex-direction:column}.btns.vert .btn{flex:0 0 46px}
.res{background:#000;border-radius:6px;padding:8px 12px;font-family:Consolas,"Courier New",monospace}
.vel{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;text-align:center}
.vel div{font-size:14px;color:#9aa4ae;font-family:Arial}
.vel b{display:block;font-family:Consolas,"Courier New",monospace;font-size:34px;color:#36e05a}
.dato{display:flex;justify-content:space-between;gap:10px;font-family:Arial;font-size:15px;line-height:1.6;color:#ddd;white-space:nowrap}
.dato b{color:#3fd6ff;font-weight:normal;font-family:Consolas,"Courier New",monospace;font-size:16px}
.cfg{display:flex;justify-content:space-between;font-family:Arial;font-size:14px;color:#9aa4ae;margin:2px 0 4px}.cfg b{color:#fff;font-size:16px;margin-left:4px}
svg.rwy{display:block;width:100%;height:64px;margin-top:4px}
.aviso{color:#ffb030;font-family:Arial;font-size:15px;font-weight:bold;min-height:20px}
.aviso.rojo{color:#ff5050}
.luz{display:inline-block;width:14px;height:14px;border-radius:50%;background:#555;margin-right:8px;vertical-align:-2px}
.luz.on{background:#ffb030;box-shadow:0 0 6px #ffb030}.luz.off{background:#36e05a}
#lista_nombres{flex:0 0 260px;display:flex;flex-direction:column;gap:5px;overflow-y:auto}
#lista_nombres div{padding:9px 10px;border-radius:5px;background:#1f2225;border:2px solid #444;font-size:15px;font-weight:bold}
#lista_nombres div.sel{border-color:#8fd0ff;background:#1d4f7a}#lista_nombres div.hecha{color:#36e05a}
#lista_items{flex:1;overflow-y:auto;background:#000;border-radius:6px;padding:6px 12px}
.it{display:flex;align-items:center;gap:8px;padding:7px 2px;border-bottom:1px solid #222;font-size:16px}
.it .p{flex:0 1 auto}.it .pt{flex:1;border-bottom:2px dotted #555;margin:0 4px;height:10px}.it .r{color:#3fd6ff;font-weight:bold}
.it.ok .p,.it.ok .r{color:#36e05a}.it .cj{width:22px;height:22px;border:2px solid #777;border-radius:4px;flex:0 0 22px;text-align:center;line-height:18px;color:#36e05a;font-weight:bold}
.sep{color:#8fd0ff;text-align:center;font-size:14px;padding:8px 0 2px;border-bottom:1px solid #444}
.info{font-size:13px;color:#9aa4ae;margin:-4px 0 0 140px;min-height:16px}
.op.pistas div{flex:0 0 auto;min-width:58px;padding:0 6px;height:32px;font-size:14px}
.op.pistas .vacio{color:#777;border:none;background:none;font-weight:normal;font-size:13px}
.veredicto{font-size:17px;font-weight:bold;text-align:center;padding:4px;border-radius:5px;min-height:10px}
.veredicto.si{color:#36e05a}.veredicto.no{color:#ff4040}
#teclado.abc{grid-template-columns:repeat(6,1fr);grid-template-rows:54px repeat(6,1fr)}
#teclado.abc #visor{grid-column:1/7}#teclado.abc .k.ok{grid-column:5/7}
#estado{position:fixed;right:8px;bottom:4px;color:#f55;font-size:14px}
</style></head><body><div id="efb">
<div id="barra">
 <div class="tab" data-h="carga">WEIGHT &amp; BALANCE</div><div class="tab" data-h="to">TAKEOFF PERF</div><div class="tab" data-h="ldg">LANDING PERF</div><div class="tab" data-h="lst">CHECKLISTS</div>
 <div id="reloj"><div class="h z"><span>UTC</span><b id="hz">--:--Z</b></div><div class="h l"><span>LCL</span><b id="hl">--:--</b></div><i id="acf"></i></div>
</div>
<div id="cuerpo"><div id="pant">

<div class="hoja" id="h_carga">
 <div class="col">
  <h2>FLIGHT PLAN</h2>
  <div class="fila"><label>SIMBRIEF ID</label><div class="campo" data-c="sbid" data-t="empty = aircraft EFB ID"></div></div>
  <div class="btns"><div class="btn az" id="b_sb">LOAD SIMBRIEF</div><div class="btn" id="b_fms">LAST .FMS PLAN</div></div>
  <div class="info" id="sb_info" style="margin-left:0"></div>
  <h2 style="margin-top:4px">NEW LOAD</h2>
  <div class="fila"><label>ZFW</label><div class="campo" data-c="zfw" data-t="kg"></div></div>
  <div class="fila"><label>FUEL</label><div class="campo" data-c="fuel" data-t="kg"></div></div>
  <div class="fila"><label>ZF CG</label><div class="campo" data-c="cgp" data-t="%MAC"></div></div>
  <div class="btns"><div class="btn" id="b_simcarga">SIM DATA</div><div class="btn ve" id="b_cargar">LOAD PLANE</div></div>
  <div class="aviso" id="av_carga"></div>
 </div>
 <div class="col">
  <h2>LOADSHEET</h2>
  <div class="res">
   <div class="dato">PAYLOAD<b id="r_pago">-</b></div>
   <div class="dato">ZFW<b id="r_zfw">-</b></div>
   <div class="dato">FUEL<b id="r_fuel">-</b></div>
   <div class="dato">TOW<b id="r_tow">-</b></div>
   <div class="dato">CG<b id="r_cg">-</b></div>
   <div class="dato" style="color:#888">MZFW / MTOW<b id="r_lim" style="color:#888">-</b></div>
  </div>
  <h2 style="margin-top:6px">CURRENT AIRCRAFT</h2>
  <div class="res">
   <div class="dato">GROSS WEIGHT<b id="s_bruto">-</b></div>
   <div class="dato">ZFW<b id="s_zfw">-</b></div>
   <div class="dato">FUEL<b id="s_fuel">-</b></div>
   <div class="dato">CG<b id="s_cg">-</b></div>
  </div>
  <h2 style="margin-top:4px">GROUND SERVICES</h2>
  <div class="btns vert"><div class="btn" id="t_eq"><span class="luz"></span>GROUND OBJECTS <span class="est"></span></div><div class="btn" id="t_cv"><span class="luz"></span>ENGINE COVERS <span class="est"></span></div></div>
 </div>
</div>

<div class="hoja" id="h_to">
 <div class="col">
  <div class="fila"><label>AIRPORT</label><div class="campo" data-c="to_apt" data-k="abc" data-t="ICAO"></div></div>
  <div class="fila"><label>RUNWAY</label><div class="op pistas" data-o="to_rwy" id="to_pistas"></div></div>
  <div class="info" id="to_info"></div>
  <div class="fila"><label>ELEVATION</label><div class="campo" data-c="to_elev" data-t="ft"></div></div>
  <div class="fila"><label>WIND</label><div class="campo" data-c="to_wind" data-t="DIR/SPD"></div></div>
  <div class="fila"><label>TEMP</label><div class="campo" data-c="to_oat" data-t="°C"></div></div>
  <div class="fila"><label>QNH</label><div class="campo" data-c="to_qnh" data-t="hPa"></div></div>
  <div class="fila"><label>SLOPE</label><div class="campo" data-c="to_slope" data-t="%"></div></div>
  <div class="fila"><label>T/O WEIGHT</label><div class="campo" data-c="to_w" data-t="kg"></div></div>
 </div>
 <div class="col">
  <div class="fila"><label>FLAPS</label><div class="op" data-o="to_flaps"><div data-v="1">F1</div><div data-v="2">F2</div><div data-v="4">F4</div></div></div>
  <div class="fila"><label>THRUST</label><div class="op" data-o="to_thr"><div data-v="1">TO-1</div><div data-v="2">TO-2</div></div></div>
  <div class="fila"><label>CONDITION</label><div class="op" data-o="to_cond"><div data-v="dry">DRY</div><div data-v="wet">WET</div></div></div>
  <div class="res"><div class="cfg"><span>T/O<b id="to_cfg">-</b></span><span><b id="to_wkg">-</b></span></div><div class="vel"><div>V1<b id="to_v1">---</b></div><div>VR<b id="to_vr">---</b></div><div>V2<b id="to_v2">---</b></div><div>VFS<b id="to_vfs">---</b></div></div>
   <div class="dato">PRESS ALT<b id="to_pa">-</b></div><div class="dato">TORA<b id="to_tora">-</b></div><div class="dato">T/O DISTANCE (EST.)<b id="to_dist">-</b></div><svg class="rwy" id="to_svg" viewBox="0 0 370 64"></svg></div>
  <div class="veredicto" id="to_ver"></div><div class="aviso" id="av_to"></div>
  <div class="btns"><div class="btn" id="b_simto">SIM DATA</div><div class="btn az" id="b_fmsto">SEND TO FMS</div></div>
 </div>
</div>

<div class="hoja" id="h_ldg">
 <div class="col">
  <div class="fila"><label>AIRPORT</label><div class="campo" data-c="ld_apt" data-k="abc" data-t="ICAO"></div></div>
  <div class="fila"><label>RUNWAY</label><div class="op pistas" data-o="ld_rwy" id="ld_pistas"></div></div>
  <div class="info" id="ld_info"></div>
  <div class="fila"><label>ELEVATION</label><div class="campo" data-c="ld_elev" data-t="ft"></div></div>
  <div class="fila"><label>WIND</label><div class="campo" data-c="ld_wind" data-t="DIR/SPD"></div></div>
  <div class="fila"><label>TEMP</label><div class="campo" data-c="ld_oat" data-t="°C"></div></div>
  <div class="fila"><label>QNH</label><div class="campo" data-c="ld_qnh" data-t="hPa"></div></div>
  <div class="fila"><label>LDG WEIGHT</label><div class="campo" data-c="ld_w" data-t="kg"></div></div>
  <div class="fila"><label>ICING</label><div class="op" data-o="ld_ice"><div data-v="0">NO</div><div data-v="1">YES</div></div></div>
 </div>
 <div class="col">
  <div class="fila"><label>FLAPS</label><div class="op" data-o="ld_flaps"><div data-v="5">F5</div><div data-v="6">FULL</div></div></div>
  <div class="fila"><label>REVERSE</label><div class="op" data-o="ld_rev"><div data-v="1">ALL OP</div><div data-v="0">NONE</div></div></div>
  <div class="fila"><label>CONDITION</label><div class="op seis" data-o="ld_cond"><div data-v="6">DRY</div><div data-v="5">GOOD</div><div data-v="4">GOOD-MED</div><div data-v="3">MEDIUM</div><div data-v="2">MED-POOR</div><div data-v="1">POOR</div></div></div>
  <div class="res"><div class="cfg"><span>LDG<b id="ld_cfg">-</b></span><span>G/A<b id="ld_ga">-</b></span><span><b id="ld_wkg">-</b></span></div><div class="vel"><div>VREF<b id="ld_vref">---</b></div><div>VAPP<b id="ld_vapp">---</b></div><div>VAC<b id="ld_vac">---</b></div><div>VFS<b id="ld_vfs">---</b></div></div>
   <div class="dato">LDG DISTANCE (EST.)<b id="ld_dist">-</b></div><div class="dato">WITH 15 % MARGIN<b id="ld_marg">-</b></div><div class="dato">LDA<b id="ld_lda">-</b></div><svg class="rwy" id="ld_svg" viewBox="0 0 370 64"></svg></div>
  <div class="veredicto" id="ld_ver"></div><div class="aviso" id="av_ldg"></div>
  <div class="btns"><div class="btn" id="b_simldg">SIM DATA</div><div class="btn az" id="b_fmsldg">SEND TO FMS</div></div>
 </div>
</div>

<div class="hoja" id="h_lst"><div id="lista_nombres"></div><div id="lista_items"></div></div>

</div><div id="teclado"></div></div></div><div id="estado"></div>
<script>
const efb=document.getElementById('efb');
function ajustar(){const s=Math.min(innerWidth/1220,innerHeight/620);efb.style.transform='scale('+s+')';
 efb.style.left=((innerWidth-1220*s)/2)+'px';efb.style.top=((innerHeight-620*s)/2)+'px'}
addEventListener('resize',ajustar);ajustar();
let AC=null,RUIDO=null;
function clic(){try{if(!AC){AC=new (window.AudioContext||window.webkitAudioContext)();
  const n=Math.floor(AC.sampleRate*0.03);RUIDO=AC.createBuffer(1,n,AC.sampleRate);const d=RUIDO.getChannelData(0);
  for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,6)}
 if(AC.state==='suspended')AC.resume();const t=AC.currentTime;
 const src=AC.createBufferSource();src.buffer=RUIDO;const bp=AC.createBiquadFilter();bp.type='lowpass';bp.frequency.value=600;
 const g=AC.createGain();g.gain.value=0.7;src.connect(bp);bp.connect(g);g.connect(AC.destination);src.start(t);
 const o=AC.createOscillator();o.type='sine';o.frequency.setValueAtTime(130,t);o.frequency.exponentialRampToValueAtTime(55,t+0.05);
 const g2=AC.createGain();g2.gain.setValueAtTime(0.6,t);g2.gain.exponentialRampToValueAtTime(0.001,t+0.07);o.connect(g2);g2.connect(AC.destination);o.start(t);o.stop(t+0.08)}catch(e){}}
function toque(el,fn){el.addEventListener('pointerdown',e=>{e.preventDefault();clic();el.classList.add('on');setTimeout(()=>el.classList.remove('on'),150);fn(e)})}
const DEF={cgp:'25',to_slope:'0',to_flaps:'2',to_thr:'1',to_cond:'dry',ld_flaps:'6',ld_rev:'1',ld_cond:'6',ld_ice:'0',hoja:'to'};
let V={};try{V=JSON.parse(localStorage.getItem('efb195')||'{}')}catch(e){}
for(const k in DEF)if(V[k]===undefined)V[k]=DEF[k];
function guardar(){try{localStorage.setItem('efb195',JSON.stringify(V))}catch(e){}}
const campos=[...document.querySelectorAll('.campo')];let activo=null,buf='';
function pintaCampo(c){const k=c.dataset.c,txt=(c===activo?buf:(V[k]||''));c.innerHTML='';c.appendChild(document.createTextNode(txt+(c===activo?'_':'')));
 const i=document.createElement('i');i.textContent=c.dataset.t;c.appendChild(i)}
function activar(c){if(activo){const a=activo;activo=null;a.classList.remove('act');pintaCampo(a)}
 activo=c;if(c){buf=V[c.dataset.c]||'';c.classList.add('act');pintaCampo(c);teclado(c.dataset.k==='abc'?'abc':'num')}visor()}
function visor(){document.getElementById('vtxt').textContent=activo?(buf||' '):'';
 document.getElementById('vnom').textContent=activo?activo.parentNode.querySelector('label').textContent:'tap a field'}
function intro(salto){if(!activo)return;const k=activo.dataset.c;V[k]=buf.trim();guardar();if(k==='to_apt'||k==='ld_apt')pideApt(k.slice(0,2));const vis=campos.filter(c=>c.offsetParent);let i=vis.indexOf(activo)+salto;
 calcular();if(i>=0&&i<vis.length)activar(vis[i]);else activar(null)}
campos.forEach(c=>{pintaCampo(c);toque(c,()=>activar(c))});
const T=document.getElementById('teclado');let modo='';
const NUM=[['1','num'],['2','num'],['3','num'],['/',''],['4','num'],['5','num'],['6','num'],['-',''],['7','num'],['8','num'],['9','num'],['.',''],
 ['L',''],['0','num'],['C',''],['R',''],['CLR','fn'],['DEL','fn'],['◄ PREV','fn'],['NEXT ►','fn'],['ABC','fn'],['',''],['ENTER','ok']];
const ABC=[['A',''],['B',''],['C',''],['D',''],['E',''],['F',''],['G',''],['H',''],['I',''],['J',''],['K',''],['L',''],['M',''],['N',''],['O',''],['P',''],['Q',''],['R',''],
 ['S',''],['T',''],['U',''],['V',''],['W',''],['X',''],['Y',''],['Z',''],['CLR','fn'],['DEL','fn'],['◄ PREV','fn'],['NEXT ►','fn'],['123','fn'],['',''],['',''],['',''],['ENTER','ok']];
function teclado(m){if(m===modo)return;modo=m;T.className=m==='abc'?'abc':'';
 T.innerHTML='<div id="visor"><span id="vnom"></span><b id="vtxt"></b></div>';
 (m==='abc'?ABC:NUM).forEach(([t,cl])=>{const d=document.createElement('div');d.className='k '+cl;d.innerHTML=t||'&nbsp;';T.appendChild(d);
  if(!t){d.style.visibility='hidden';return}
  toque(d,()=>{if(t==='ABC'){teclado('abc');visor();return}if(t==='123'){teclado('num');visor();return}if(!activo)return;
   if(t==='CLR')buf='';else if(t==='DEL')buf=buf.slice(0,-1);else if(t==='ENTER'){intro(1);return}
   else if(t==='◄ PREV'){intro(-1);return}else if(t==='NEXT ►'){intro(1);return}else if(buf.length<10)buf+=t;
   pintaCampo(activo);visor()})});visor()}
teclado('num');
document.querySelectorAll('.op').forEach(o=>{const k=o.dataset.o;[...o.children].forEach(d=>{
 toque(d,()=>{V[k]=d.dataset.v;guardar();pintaOps();calcular()})})});
function pintaOps(){document.querySelectorAll('.op').forEach(o=>[...o.children].forEach(d=>d.classList.toggle('sel',V[o.dataset.o]===d.dataset.v)))}
pintaOps();
document.querySelectorAll('.tab').forEach(t=>toque(t,()=>verHoja(t.dataset.h)));
function verHoja(h){V.hoja=h;guardar();activar(null);document.querySelectorAll('.tab').forEach(t=>t.classList.toggle('sel',t.dataset.h===h));
 document.querySelectorAll('.hoja').forEach(x=>x.classList.toggle('sel',x.id==='h_'+h));document.body.classList.toggle('sinteclado',h==='lst');calcular()}
const $=id=>document.getElementById(id);
function n(k){const t=(V[k]||'').replace(',','.');if(t==='')return NaN;return parseFloat(t)}
function interp(x,x0,y0,x1,y1){return x1===x0?y0:y0+(y1-y0)*(x-x0)/(x1-x0)}
function tabla(filas,x,col){ // interpola la columna col según la columna 0; null si x queda fuera por arriba
 if(!filas||!filas.length)return null;if(x<=filas[0][0])return filas[0][col];
 for(let i=1;i<filas.length;i++)if(x<=filas[i][0])return interp(x,filas[i-1][0],filas[i-1][col],filas[i][0],filas[i][col]);return null}
function miles(x){return String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g,',')}
function kg(x){return isFinite(x)?miles(x)+' kg':'-'}
function qnh(k){let q=n(k);if(q>25&&q<35)q=q*33.8639;return q} // también vale en inHg (29.92)
const APTS={to:null,ld:null};
function pistaSel(p){const a=APTS[p];return a&&a.pistas?a.pistas.find(r=>r.id===V[p+'_rwy']):null}
function pista(k){const p=k.slice(0,2),r=pistaSel(p);if(r&&r.rumbo_m!==null&&r.rumbo_m!==undefined)return r.rumbo_m;
 const m=/^(\d{1,2})/.exec(V[k]||'');return m?((parseInt(m[1],10)%36)||36)*10:NaN}
async function pideApt(p,despues){const icao=(V[p+'_apt']||'').toUpperCase();const cont=$(p+'_pistas');
 if(!icao){APTS[p]=null;pintaPistas(p);return}cont.innerHTML='<div class="vacio">searching '+icao+'...</div>';
 try{const r=await (await fetch('/aeropuerto?icao='+encodeURIComponent(icao),{cache:'no-store'})).json();APTS[p]=r;if(r.error&&!/not found/.test(r.error))setTimeout(()=>pideApt(p),5000);
  if(r.pistas&&!r.pistas.some(x=>x.id===V[p+'_rwy']))V[p+'_rwy']='';if(despues)despues(r);guardar()}
 catch(e){APTS[p]={error:'no connection'}}pintaPistas(p);calcular()}
function pintaPistas(p){const cont=$(p+'_pistas'),a=APTS[p];cont.innerHTML='';
 if(!a){cont.innerHTML='<div class="vacio">enter the airport</div>';$(p+'_info').textContent='';return}
 if(a.error){cont.innerHTML='<div class="vacio">'+a.error+'</div>';$(p+'_info').textContent='';return}
 a.pistas.forEach(r=>{const d=document.createElement('div');d.textContent=r.id;d.dataset.v=r.id;d.classList.toggle('sel',V[p+'_rwy']===r.id);
  toque(d,()=>{activar(null);V[p+'_rwy']=r.id;if(isFinite(a.elev))V[p+'_elev']=String(Math.round(a.elev));guardar();campos.forEach(pintaCampo);pintaPistas(p);calcular()});cont.appendChild(d)});
 const r=pistaSel(p);$(p+'_info').textContent=(a.nombre||'')+(r?' · '+r.id+': '+miles(r.largo)+' m x '+r.ancho+' m, '+r.sup+', HDG '+(r.rumbo_m!==null&&r.rumbo_m!==undefined?String(Math.round(r.rumbo_m)).padStart(3,'0')+'°':'?'):'')+(isFinite(a.elev)?' · '+miles(a.elev)+' ft':'')}
function viento(k){const m=/^(\d{1,3})\/(\d{1,3})$/.exec(V[k]||'');return m?[parseInt(m[1],10),parseInt(m[2],10)]:(V[k]?null:[0,0])}
function componentes(rwy,w){const a=(w[0]-rwy)*Math.PI/180;return {cara:w[1]*Math.cos(a),cruz:w[1]*Math.sin(a)}}
function txtComp(c){if(!c)return '-';const h=Math.round(c.cara),x=Math.round(Math.abs(c.cruz));
 return (h>=0?'HEAD '+h:'TAIL '+(-h))+' kt · X-WIND '+x+' kt'}
function marca(k,mal){const c=document.querySelector('.campo[data-c="'+k+'"]');if(c)c.classList.toggle('mal',!!mal)}
let PERF=null,SIM={},TIERRA={},AVISO='',CERCA='';
async function cargaPerf(){try{const r=await (await fetch('/perf',{cache:'no-store'})).json();if(r.datos){PERF=r.datos;$('acf').textContent=r.icao;calcular()}
 else setTimeout(cargaPerf,3000)}catch(e){setTimeout(cargaPerf,3000)}}
function C(k){return PERF&&PERF.conf[k]?PERF.conf[k][0]:NaN}
function calcCarga(){const zfw=n('zfw'),fuel=n('fuel'),cgp=n('cgp');const av=[];
 const oew=C('OEW'),mzfw=C('MZFW'),mtow=C('MTOW');let cap=0;if(PERF)PERF.fuel.forEach(f=>cap+=f[4]);
 marca('zfw',zfw<oew);marca('fuel',fuel>cap||fuel<0);
 if(isFinite(zfw)&&zfw<oew)av.push('ZFW BELOW EMPTY WEIGHT ('+kg(oew)+')');
 if(zfw>mzfw)av.push('ZFW ABOVE MZFW');if(fuel>cap)av.push('FUEL ABOVE TANK CAPACITY ('+kg(cap)+')');
 if(zfw+fuel>mtow)av.push('TOW ABOVE MTOW');
 const lim=PERF?PERF.conf.CGLIM:null;if(lim&&(cgp<lim[0]||cgp>lim[2]))av.push('CG OUT OF LIMITS ('+lim[0]+'-'+lim[2]+' %MAC)');
 let cgTow=NaN;if(PERF&&isFinite(zfw)&&isFinite(fuel)&&isFinite(cgp)){const mac=PERF.conf.MAC;const zarm=mac[0]+cgp/100*mac[1];let mom=zfw*zarm,m=zfw;
  PERF.fuel.forEach(f=>{const q=Math.min(f[4],fuel*f[4]/cap);mom+=q*interp(q,0,f[2],f[4],f[3]);m+=q});cgTow=((mom/m)-mac[0])/mac[1]*100}
 $('r_pago').textContent=kg(zfw-oew);$('r_zfw').textContent=kg(zfw);$('r_fuel').textContent=kg(fuel);$('r_tow').textContent=kg(zfw+fuel);
 $('r_cg').textContent=isFinite(cgp)?cgp.toFixed(1)+' % ZFW · '+(isFinite(cgTow)?cgTow.toFixed(1):'-')+' % TOW':'-';
 $('r_lim').textContent=kg(mzfw)+' / '+kg(mtow);
 const a=$('av_carga');a.className='aviso'+(av.length?' rojo':'');a.textContent=av.join(' · ')||AVISO;return av.length===0&&isFinite(zfw)&&isFinite(fuel)}
toque($('b_simcarga'),()=>{activar(null);const oew=SIM.vacio||C('OEW');if(isFinite(SIM.pago))V.zfw=String(Math.round(oew+SIM.pago));if(isFinite(SIM.comb))V.fuel=String(Math.round(SIM.comb));const cg=cgSim();if(isFinite(cg))V.cgp=cg.toFixed(1);guardar();campos.forEach(pintaCampo);calcular()});
toque($('b_cargar'),()=>{if(!calcCarga()||!PERF){$('av_carga').textContent='CHECK THE DATA BEFORE LOADING';return}
 const zfw=n('zfw'),fuel=n('fuel'),cgp=n('cgp'),mac=PERF.conf.MAC,oew=SIM.vacio||C('OEW');let cap=0;PERF.fuel.forEach(f=>cap+=f[4]);
 const izq=Math.min(PERF.fuel[0][4],fuel/2),der=Math.min(PERF.fuel[1]?PERF.fuel[1][4]:0,fuel-izq);
 const cg=(mac[0]+cgp/100*mac[1])-C('OECG');
 fetch('/cargar?pago='+(zfw-oew).toFixed(0)+'&cg='+cg.toFixed(3)+'&izq='+izq.toFixed(0)+'&der='+der.toFixed(0)).catch(()=>{})});
function cgSim(){if(!PERF||!isFinite(SIM.cgref))return NaN;const mac=PERF.conf.MAC;return ((C('OECG')+SIM.cgref)-mac[0])/mac[1]*100}
toque($('b_sb'),async()=>{activar(null);const inf=$('sb_info');inf.textContent='Requesting latest SimBrief plan...';
 try{const r=await (await fetch('/simbrief?id='+encodeURIComponent(V.sbid||''),{cache:'no-store'})).json();
  if(r.error){inf.textContent=r.error;return}
  if(r.zfw)V.zfw=String(r.zfw);if(r.rampa)V.fuel=String(r.rampa);if(r.tow)V.to_w=String(r.tow);if(r.ldw)V.ld_w=String(r.ldw);
  if(r.salida){V.to_apt=r.salida;V.to_rwy=r.pista_salida||'';pideApt('to')}if(r.llegada){V.ld_apt=r.llegada;V.ld_rwy=r.pista_llegada||'';pideApt('ld')}
  guardar();campos.forEach(pintaCampo);calcular();
  inf.textContent=(r.vuelo?r.vuelo+' · ':'')+r.salida+(r.pista_salida?' '+r.pista_salida:'')+' → '+r.llegada+(r.pista_llegada?' '+r.pista_llegada:'')+' · '+(r.pax||0)+' pax'+(r.avion&&r.avion!=='E195'?' · WARNING: plan is for a '+r.avion:'')}
 catch(e){inf.textContent='No connection with the plugin'}});
toque($('b_fms'),async()=>{activar(null);const inf=$('sb_info');inf.textContent='Looking for the latest plan in Output/FMS plans...';
 try{const r=await (await fetch('/plan',{cache:'no-store'})).json();if(r.error){inf.textContent=r.error;return}
  if(r.salida){V.to_apt=r.salida;V.to_rwy=r.pista_salida;pideApt('to')}if(r.llegada){V.ld_apt=r.llegada;V.ld_rwy=r.pista_llegada;pideApt('ld')}guardar();campos.forEach(pintaCampo);calcular();
  inf.textContent=r.archivo+' ('+r.fecha+'): '+r.salida+' → '+r.llegada+'. Weights and fuel: SIM DATA or by hand.'}
 catch(e){inf.textContent='No connection with the plugin'}});
['eq','cv'].forEach(id=>toque($('t_'+id),()=>fetch('/tierra?id='+id).catch(()=>{})));
let TO=null;
function calcTO(){const av=[];TO=null;['to_v1','to_vr','to_v2','to_vfs'].forEach(i=>$(i).textContent='---');$('to_pa').textContent='-';$('to_dist').textContent='-';verTO(null,'');$('to_svg').innerHTML='';$('to_cfg').textContent='F'+V.to_flaps+' · TO-'+V.to_thr;$('to_wkg').textContent=isFinite(n('to_w'))?miles(n('to_w'))+' KG':'-';
 const fin=t=>{const a=$('av_to');a.className='aviso'+(av.length?' rojo':'');a.textContent=av.join(' · ')||t||'';if(av.length)verTO(false,'TAKEOFF NOT POSSIBLE');};
 if(!PERF){fin('Waiting for the aircraft tables...');return}
 const elev=n('to_elev'),oat=n('to_oat'),q=qnh('to_qnh'),w=n('to_w'),sl=n('to_slope')||0,rwy=pista('to_rwy'),wi=viento('to_wind');
 marca('to_wind',!wi);const rs=pistaSel('to');$('to_tora').textContent=rs?miles(rs.tora)+' m':'-';marca('to_qnh',isFinite(q)&&(q<900||q>1070));
 if(!isFinite(elev)||!isFinite(oat)||!isFinite(q)||!isFinite(w)){fin('ENTER TAKEOFF DATA');return}
 const pa=elev+(1013.25-q)*27;$('to_pa').textContent=Math.round(pa)+' ft';
 const c=(wi&&isFinite(rwy))?componentes(rwy,wi):{cara:0,cruz:0};
 const t=PERF.takeoff[V.to_flaps+' '+V.to_thr];if(!t){av.push('NO DATA FOR F'+V.to_flaps+' WITH TO-'+V.to_thr);fin();return}
 const pa0=Math.max(pa,0);const b=t.blocks.find(b=>b.cond.some(r=>pa0>=r[0]&&pa0<r[1]&&oat>=r[2]&&oat<=r[3]));
 if(!b){av.push('NO DATA FOR THESE CONDITIONS (ALTITUDE/TEMP)');fin();return}
 const v1=tabla(b.data,w,1),vr=tabla(b.data,w,2),v2=tabla(b.data,w,3);
 if(v1===null){av.push('WEIGHT ABOVE MAXIMUM FOR THIS ALTITUDE AND TEMP');fin();return}
 if(w>C('MTOW'))av.push('WEIGHT ABOVE MTOW');
 let c1=0,k=t.corr;if(V.to_cond==='wet')c1+=k.WET||0;c1+=(k.UP||0)*sl;if(c.cara>=0)c1+=(k.HEAD||0)*c.cara;else c1+=(k.TAIL||0)*(-c.cara);
 const V1=Math.min(Math.round(v1+c1),Math.round(vr)),VR=Math.round(vr),V2=Math.round(v2),VF=tabla(PERF.vfs,w,1);
 TO={v1:V1,vr:VR,v2:V2,vfs:VF!==null?Math.round(VF):null};
 $('to_v1').textContent=V1;$('to_vr').textContent=VR;$('to_v2').textContent=V2;$('to_vfs').textContent=TO.vfs||'---';
 const sig=Math.pow(1-6.8756e-6*pa,5.2559)/((oat+273.15)/288.15);
 const hw=c.cara>=0?0.5*c.cara:1.5*c.cara;
 let d=2179*Math.pow(w/52290,2)*Math.pow(sig,-1.7)*({1:1.08,2:1,4:0.93}[V.to_flaps]||1)*(V.to_thr==='2'?1.08:1)*(V.to_cond==='wet'?1.15:1)*(sl>=0?1+0.07*sl:1+0.03*sl)*Math.pow(Math.max(0.3,(VR-hw)/VR),2);
 $('to_dist').textContent=miles(d)+' m';pistaSvg('to_svg',rs?rs.id:'',rs?rs.tora:NaN,d,!av.length&&rs&&d<=rs.tora,false);
 if(av.length)verTO(false,'TAKEOFF NOT POSSIBLE');
 else if(rs)verTO(d<=rs.tora,d<=rs.tora?'TAKEOFF POSSIBLE · '+miles(rs.tora-d)+' m SPARE':'TAKEOFF NOT POSSIBLE · '+miles(d-rs.tora)+' m SHORT');
 else verTO(null,'SELECT RUNWAY');
 fin(AVISO)}
function pistaSvg(id,num,total,dist,ok,aterr){const e=$(id);if(!isFinite(total)||!isFinite(dist)||!num){e.innerHTML='';return}
 const X0=30,X1=360,Y=22,H=30,XS=X0+24,esc=(X1-XS)/Math.max(total,dist),xd=Math.min(X1+6,XS+dist*esc),col=ok?'#36e05a':'#ff4040';
 let lin;if(aterr){const xt=XS+Math.min(dist,total)*0.08*esc;lin='M'+(XS-10)+' '+(Y-12)+' L'+xt+' '+(Y+H-9)+' L'+xd+' '+(Y+H-7)}
 else{const xr=XS+(dist*0.85)*esc;lin='M'+XS+' '+(Y+H-7)+' L'+xr+' '+(Y+H-9)+' L'+xd+' '+(Y+4)}
 e.innerHTML='<rect x="'+X0+'" y="'+Y+'" width="'+(X1-X0)+'" height="'+H+'" fill="none" stroke="#fff" stroke-width="2"/>'+
  '<text x="'+(X0+10)+'" y="'+(Y+H/2)+'" fill="#fff" font-size="13" font-family="Arial" font-weight="bold" text-anchor="middle" dominant-baseline="middle" transform="rotate(90 '+(X0+10)+' '+(Y+H/2)+')">'+num+'</text>'+
  '<path d="'+lin+'" fill="none" stroke="'+col+'" stroke-width="3"/><line x1="'+xd+'" y1="'+(Y+H-13)+'" x2="'+xd+'" y2="'+(Y+H-1)+'" stroke="'+col+'" stroke-width="3"/>'+
  '<text x="'+Math.min(Math.max(xd,X0+80),X1-60)+'" y="'+(Y-6)+'" fill="'+col+'" font-size="14" font-family="Arial" font-weight="bold" text-anchor="middle">'+miles(dist)+' M</text>'+
  '<text x="'+(X1-4)+'" y="'+(Y+H-5)+'" fill="#fff" font-size="13" font-family="Arial" font-weight="bold" text-anchor="end">'+miles(total)+' M</text>'}
function verTO(ok,txt){const e=$('to_ver');e.className='veredicto'+(ok===true?' si':ok===false?' no':'');e.textContent=txt||''}
toque($('b_simto'),()=>{rellenaSim('to');V.to_w=isFinite(SIM.bruto)?String(Math.round(SIM.bruto)):V.to_w;
 if(CERCA&&SIM.suelo){V.to_apt=CERCA;pideApt('to',a=>{if(!a.pistas||!isFinite(SIM.rumbo))return;let mej=null,dm=999;
  a.pistas.forEach(r=>{const h=(r.rumbo_m!==null&&r.rumbo_m!==undefined)?r.rumbo_m:(parseInt(r.id,10)*10);const x=Math.abs(((h-SIM.rumbo)+540)%360-180);if(x<dm){dm=x;mej=r}});
  if(mej&&dm<30){V.to_rwy=mej.id;if(isFinite(a.elev))V.to_elev=String(Math.round(a.elev))}campos.forEach(pintaCampo)})}
 guardar();campos.forEach(pintaCampo);calcular()});
toque($('b_fmsto'),()=>{if(!TO){$('av_to').textContent='COMPUTE FIRST';return}
 fetch('/fms?modo=to&v1='+TO.v1+'&vr='+TO.vr+'&v2='+TO.v2+(TO.vfs?'&vfs='+TO.vfs:'')).catch(()=>{})});
let LD=null;
function calcLDG(){const av=[];LD=null;['ld_vref','ld_vapp','ld_vac','ld_vfs'].forEach(i=>$(i).textContent='---');$('ld_dist').textContent='-';$('ld_svg').innerHTML='';$('ld_cfg').textContent=V.ld_flaps==='6'?'FULL':'F'+V.ld_flaps;$('ld_ga').textContent='-';$('ld_wkg').textContent=isFinite(n('ld_w'))?miles(n('ld_w'))+' KG':'-';
 const fin=t=>{const a=$('av_ldg');a.className='aviso'+(av.length?' rojo':'');a.textContent=av.join(' · ')||t||'';};
 if(!PERF){fin('Waiting for the aircraft tables...');return}
 const elev=n('ld_elev'),oat=n('ld_oat'),q=qnh('ld_qnh'),w=n('ld_w'),rwy=pista('ld_rwy'),wi=viento('ld_wind'),ice=V.ld_ice==='1'?' ICE':'';
 marca('ld_wind',!wi);const rs=pistaSel('ld');$('ld_lda').textContent=rs?miles(rs.lda)+' m':'-';$('ld_ver').className='veredicto';$('ld_ver').textContent='';$('ld_marg').textContent='-';
 if(!isFinite(w)){fin('ENTER LANDING DATA');return}
 const ak=Object.keys(PERF.appr).find(k=>k.startsWith(V.ld_flaps+' ')&&(k.endsWith(' ICE')===!!ice));
 if(!ak){av.push('NO DATA FOR THESE FLAPS');fin();return}$('ld_ga').textContent='F'+ak.split(' ')[1];
 const vac=tabla(PERF.appr[ak],w,1),vref=tabla(PERF.appr[ak],w,2);if(vref===null){av.push('WEIGHT OUTSIDE THE TABLES');fin();return}
 if(w>C('MLW'))av.push('WEIGHT ABOVE MLW');
 const c=(wi&&isFinite(rwy))?componentes(rwy,wi):{cara:0,cruz:0};
 const add=Math.max(5,Math.min(20,c.cara/2)),VREF=Math.round(vref),VAPP=Math.round(vref+add),VF=tabla(PERF.vfs,w,1);
 LD={vref:VREF,vapp:VAPP,vac:Math.round(vac),vfs:VF!==null?Math.round(VF):null};
 $('ld_vref').textContent=VREF;$('ld_vapp').textContent=VAPP;$('ld_vac').textContent=LD.vac;$('ld_vfs').textContent=LD.vfs||'---';
 if(isFinite(elev)&&isFinite(q)){const pa=Math.max(0,elev+(1013.25-q)*27),cc=parseInt(V.ld_cond,10);
  const dist=t=>{if(!t)return NaN;const f=t.data;let i=1;while(i<f.length-1&&pa>f[i][0])i++;
   const a=f[i-1],b=f[i],d1=interp(pa,a[0],a[2],b[0],b[2]),d2=interp(pa,a[0],a[4],b[0],b[4]);let d=interp(w,a[1],d1,a[3],d2);const k=t.corr;
   d+=(k.VAPP||0)*Math.max(0,VAPP-VREF-5)/5;if(c.cara<0)d+=(k.TAIL||0)*(-c.cara)/5;
   if(isFinite(oat)){const isa=15-1.98*pa/1000;d+=(k.ISA||0)*Math.max(0,oat-isa)}if(V.ld_rev!=='1')d+=k.REV||0;return d};
  const fl=V.ld_flaps+ice,d6=dist(PERF.landing[fl+' 6']),d1=dist(PERF.landing[fl+' 1']),d=interp(cc,6,d6,1,d1);
  $('ld_dist').textContent=isFinite(d)?miles(d)+' m':'-';
  if(isFinite(d)){const dm=d*1.15;$('ld_marg').textContent=miles(dm)+' m';
   if(rs){const ok=dm<=rs.lda;pistaSvg('ld_svg',rs.id,rs.lda,d,ok,true);$('ld_ver').className='veredicto '+(ok?'si':'no');$('ld_ver').textContent=ok?'LANDING POSSIBLE · '+miles(rs.lda-dm)+' m SPARE':'LANDING NOT POSSIBLE · '+miles(dm-rs.lda)+' m SHORT'}}}
 fin(AVISO)}
toque($('b_simldg'),()=>{rellenaSim('ld');V.ld_w=isFinite(SIM.bruto)?String(Math.round(SIM.bruto)):V.ld_w;guardar();campos.forEach(pintaCampo);calcular()});
toque($('b_fmsldg'),()=>{if(!LD){$('av_ldg').textContent='COMPUTE FIRST';return}
 fetch('/fms?modo=ldg&vref='+LD.vref+'&vapp='+LD.vapp+'&vac='+LD.vac+(LD.vfs?'&vfs='+LD.vfs:'')).catch(()=>{})});
function rellenaSim(p){activar(null);const ae=APTS[p]&&isFinite(APTS[p].elev)&&p==='ld';if(ae)V.ld_elev=String(Math.round(APTS[p].elev));else if(isFinite(SIM.elev))V[p+'_elev']=String(Math.round(SIM.elev*3.28084));if(isFinite(SIM.oat))V[p+'_oat']=String(Math.round(SIM.oat));
 const q=isFinite(SIM.qnh_pa)&&SIM.qnh_pa>50000?SIM.qnh_pa/100:(isFinite(SIM.qnh_in)?SIM.qnh_in*33.8639:NaN);if(isFinite(q))V[p+'_qnh']=String(Math.round(q));
 if(isFinite(SIM.vdir)&&isFinite(SIM.vvel))V[p+'_wind']=String(Math.round(SIM.vdir/10)*10%360||360).padStart(3,'0')+'/'+Math.round(SIM.vvel);
}
function calcular(){calcCarga();calcTO();calcLDG()}
let LISTAS=[],LSEL=0,MARCAS={};try{MARCAS=JSON.parse(localStorage.getItem('efb195_marcas')||'{}')}catch(e){}
async function cargaListas(){try{const r=await (await fetch('/listas',{cache:'no-store'})).json();if(r.listas&&r.listas.length){LISTAS=r.listas;pintaListas()}else setTimeout(cargaListas,3000)}catch(e){setTimeout(cargaListas,3000)}}
function pintaListas(){const N=$('lista_nombres'),I=$('lista_items');N.innerHTML='';I.innerHTML='';
 LISTAS.forEach((l,i)=>{const d=document.createElement('div');d.textContent=l.nombre;const it=l.items.filter(x=>x.p);
  d.className=(i===LSEL?'sel ':'')+(it.length&&it.every((x,j)=>MARCAS[i+'_'+l.items.indexOf(x)])?'hecha':'');toque(d,()=>{LSEL=i;pintaListas()});N.appendChild(d)});
 const l=LISTAS[LSEL];if(!l)return;
 l.items.forEach((x,j)=>{const d=document.createElement('div');if(x.sep!==undefined){d.className='sep';d.textContent=x.sep||' ';I.appendChild(d);return}
  if(x.blanco){d.style.height='14px';I.appendChild(d);return}const k=LSEL+'_'+j;d.className='it'+(MARCAS[k]?' ok':'');
  d.innerHTML='<span class="cj">'+(MARCAS[k]?'✓':'')+'</span><span class="p"></span><span class="pt"></span><span class="r"></span>';
  d.querySelector('.p').textContent=x.p;d.querySelector('.r').textContent=x.r;
  toque(d,()=>{MARCAS[k]=!MARCAS[k];try{localStorage.setItem('efb195_marcas',JSON.stringify(MARCAS))}catch(e){}pintaListas()});I.appendChild(d)});
 const b=document.createElement('div');b.className='btn';b.style.margin='10px 0';b.textContent='RESET THIS CHECKLIST';
 toque(b,()=>{Object.keys(MARCAS).forEach(k=>{if(k.startsWith(LSEL+'_'))delete MARCAS[k]});try{localStorage.setItem('efb195_marcas',JSON.stringify(MARCAS))}catch(e){}pintaListas()});I.appendChild(b)}
let fallos=0,avisoHasta=0;
function hhmm(s,suf){return(s==null||!isFinite(s))?'--:--'+suf:String(Math.floor(s/3600)%24).padStart(2,'0')+':'+String(Math.floor(s/60)%60).padStart(2,'0')+suf}
async function bucle(){try{const d=await (await fetch('/estado',{cache:'no-store'})).json();SIM=d.sim||{};TIERRA=d.tierra||{};CERCA=d.cerca||'';fallos=0;$('estado').textContent='';
  if(d.aviso&&d.aviso!==AVISO){AVISO=d.aviso;avisoHasta=Date.now()+6000;calcular()}if(AVISO&&Date.now()>avisoHasta){AVISO='';calcular()}
  $('s_bruto').textContent=kg(SIM.bruto);$('s_fuel').textContent=kg(SIM.comb);$('s_zfw').textContent=kg((SIM.vacio||C('OEW'))+SIM.pago);const cs=cgSim();$('s_cg').textContent=isFinite(cs)?cs.toFixed(1)+' % MAC':'-';
  ['eq','cv'].forEach(id=>{const t=TIERRA[id],l=$('t_'+id).querySelector('.luz');l.className='luz'+(t&&t.v!==null?(t.v>0.5?' on':' off'):'');$('t_'+id).querySelector('.est').textContent=t&&t.v!==null?(t.v>0.5?'ON':'OFF'):'';$('t_'+id).style.opacity=t&&t.ok?1:0.4});
  $('hz').textContent=hhmm(SIM.zulu,'Z');$('hl').textContent=hhmm(SIM.local,'')}
 catch(e){fallos++;if(fallos>2)$('estado').textContent='no connection with X-Plane'}setTimeout(bucle,1000)}
verHoja(V.hoja);pintaPistas('to');pintaPistas('ld');setTimeout(()=>{pideApt('to');pideApt('ld')},500);cargaPerf();cargaListas();bucle();
</script></body></html>
"""
'''))

