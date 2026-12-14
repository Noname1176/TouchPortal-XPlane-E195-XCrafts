import sys, os, socket, struct, threading, time, json
SRC=sys.argv[1]; sys.path.insert(0,SRC); os.chdir(SRC)
import logging; logging.basicConfig(level=logging.WARNING)
import xplane
xplane.RECONNECT_TIMEOUT=1; xplane.SOCKET_TIMEOUT=2
class TP:
    def __init__(s): s.st={}; s.n=0
    def createState(s,stateId,description,value): s.st[stateId]=value
    def stateUpdate(s,k,v): s.st[k]=v; s.n+=1
    def isConnected(s): return True
    def removeState(s,stateId): pass
# fake X-Plane
srv=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); srv.bind(('127.0.0.1',0)); port=srv.getsockname()[1]
subs={}; lock=threading.Lock(); vals={}
def server():
    srv.settimeout(0.2)
    while True:
        try: data,addr=srv.recvfrom(2000)
        except socket.timeout:
            data=None
        if data and data[:5]==b'RREF\x00':
            freq,idx=struct.unpack('<ii',data[5:13]); path=data[13:].split(b'\x00')[0].decode()
            with lock:
                if freq==0: subs.pop(idx,None)
                else: subs[idx]=(path,addr)
        with lock:
            items=list(subs.items())
        if items:
            pkt=b'RREF,'+b''.join(struct.pack('<if',i,vals.get(p,1.0)) for i,(p,a) in items[:180])
            srv.sendto(pkt,items[0][1][1])
threading.Thread(target=server,daemon=True).start()
tp=TP(); x=xplane.XPlane(tp)
x.connect=lambda: None
x.init()
pages=list(x.pages.keys()); print('paginas',pages)
E195=[p for p in pages if 'Prueba' not in p]
# TP abierto sin simulador: el usuario pasa por todas las paginas (entra en la nueva y luego sale de la vieja)
prev=None
for p in E195+[E195[1]]:
    x.entering_page(p)
    if prev: x.leaving_page(prev)
    prev=p
actual=prev
need=set(x.pages[actual].keys())
print('pagina actual',actual,'necesita',len(need),'cuenta',len(x.datarefs_to_monitor))
assert set(x.datarefs_to_monitor)==need, 'cuentas mal'
# arranca X-Plane
x.beacon_data={'IP':'127.0.0.1','Port':port}
x.socket=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
x.start()
time.sleep(1.0)
with lock: pedidos=set(p for p,a in subs.values())
print('pedidos a X-Plane',len(pedidos)); assert pedidos==need
# estados actualizados
time.sleep(0.5)
ok=[st for st in x.states.values() if set(st.dataref_paths)<=need]
print('estados de la pagina con valor', sum(1 for st in ok if tp.st.get(st.internal_name) not in ('None',None)), 'de', len(ok))
# cambio de pagina conectado
for p in E195:
    x.entering_page(p); x.leaving_page(actual); actual=p
    time.sleep(0.3)
    with lock: pedidos=set(pp for pp,a in subs.values())
    need=set(x.pages[actual].keys())
    assert need<=pedidos, (p,len(need-pedidos)); assert len(pedidos)<=xplane.MAX_DREF_COUNT+1
print('cambios de pagina conectado OK, pedidos ahora',len(pedidos))
# X-Plane pierde las suscripciones (avion recargado) -> resync las recupera
with lock: subs.clear()
for i in range(xplane.RESYNC_EVERY): x.resync()
time.sleep(0.3)
with lock: pedidos=set(pp for pp,a in subs.values())
print('tras perder suscripciones y resync:',len(pedidos),'necesarias',len(need)); assert need<=pedidos
# limite: forzar limite pequeño y comprobar pendientes
n0=tp.n; x.resync(); x.resync(); x.resync(); print('estados reenviados en resync completo', tp.n-n0)
print('TODO OK')
os._exit(0)
