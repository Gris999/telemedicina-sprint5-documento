# Diagrama de red en formato draw.io (íconos Cisco, líneas ortogonales)
import html
C = []; E = []; n = [1]
def nid(): n[0] += 1; return f"n{n[0]}"
def nodo(lbl, est, x, y, w, h):
    i = nid(); C.append(f'<mxCell id="{i}" value="{html.escape(lbl.replace(chr(10), "<br>"))}" style="verticalLabelPosition=bottom;verticalAlign=top;html=1;{est};fontSize=10;labelBackgroundColor=#ffffff;" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'); return i
def arista(a, b, lbl="", pts=(), ex=None, en=None, pos=0):
    i = nid(); st = "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=none;fontSize=9;labelBackgroundColor=#ffffff;"
    if ex: st += f"exitX={ex[0]};exitY={ex[1]};exitDx=0;exitDy=0;"
    if en: st += f"entryX={en[0]};entryY={en[1]};entryDx=0;entryDy=0;"
    p = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts)
    C.append(f'<mxCell id="{i}" value="{html.escape(lbl)}" style="{st}" edge="1" parent="1" source="{a}" target="{b}"><mxGeometry x="{pos}" relative="1" as="geometry">{"<Array as=\"points\">"+p+"</Array>" if p else ""}</mxGeometry></mxCell>')
CIS = "shape=mxgraph.cisco."
SRV = CIS + "servers.fileserver;fillColor=#036897;strokeColor=#ffffff;aspect=fixed"
usr = nodo("Usuario\nWeb / Móvil", "shape=umlActor", 20, 60, 30, 60)
nube = nodo("Internet / WAN\n«Network»\nproveedor de internet", "ellipse;shape=cloud;fillColor=#dae8fc;strokeColor=#6c8ebf;verticalLabelPosition=middle;verticalAlign=middle;labelBackgroundColor=none", 110, 45, 160, 90)
rt = nodo("«Router»", CIS + "routers.router;fillColor=#036897;strokeColor=#ffffff", 330, 65, 62, 42)
fw1 = nodo("«Firewall»", CIS + "security.firewall;fillColor=#036897;strokeColor=#ffffff;verticalLabelPosition=top;verticalAlign=bottom", 470, 50, 40, 70)
fw2 = nodo("«Firewall»", CIS + "security.firewall;fillColor=#036897;strokeColor=#ffffff;verticalLabelPosition=top;verticalAlign=bottom", 760, 50, 40, 70)
lap = nodo("«Equipo administrador»", CIS + "computers_and_peripherals.laptop;fillColor=#036897;strokeColor=#ffffff", 960, 60, 70, 45)
sw1 = nodo("«Switch»", CIS + "switches.workgroup_switch;fillColor=#036897;strokeColor=#ffffff;labelPosition=left;verticalLabelPosition=middle;align=right;verticalAlign=middle", 290, 230, 90, 34)
sw2 = nodo("«Switch»", CIS + "switches.workgroup_switch;fillColor=#036897;strokeColor=#ffffff;labelPosition=left;verticalLabelPosition=middle;align=right;verticalAlign=middle", 820, 230, 130, 34)
arista(usr, nube, "HTTPS / WSS"); arista(nube, rt, "TCP/IP"); arista(rt, fw1, "TCP/IP")
arista(fw1, fw2, "VPN"); arista(fw2, lap, "SSH")
arista(fw1, sw1, "LAN interna", pts=[(490, 180), (335, 180)])
arista(fw2, sw2, "Cloud / Servicios externos", pts=[(780, 180), (885, 180)])
izq = [("«Web Server»\nVercel - Frontend", 170), ("«STUN / TURN»\n:3478 UDP", 313.5), ("«Servidor DNS»", 430)]
der = [("Render - Backend\nFastAPI «Cloud Service»", 560), ("Inferencia IA\nONNX «Cloud Service»", 690),
       ("PostgreSQL - Neon\n«Database Server»", 863.5), ("Cloudflare R2\n«Store Service»", 970),
       ("HAPI FHIR R4\n«External Service»", 1100), ("FCM / SMS\n«External Service»", 1230)]
def rama(sw, sx, sw_w, items, lbls):
    cx = sx + sw_w / 2
    for k, ((lbl, x), et) in enumerate(zip(items, lbls)):
        s = nodo(lbl, SRV, x, 380, 43, 62)
        sc = x + 21.5
        if abs(sc - cx) < 5:
            arista(sw, s, et, pos=0.65); continue
        lado = 1 if sc > cx else -1
        orden = sorted([xx + 21.5 for _, xx in items if (xx + 21.5 - cx) * lado > 5], key=lambda v: abs(v - cx))
        j = orden.index(sc)
        exx = 0.5 + lado * (0.1 + 0.11 * j)
        by = 330 - 16 * j
        arista(sw, s, et, pts=[(sx + sw_w * exx, by), (sc, by)], ex=(exx, 1))
rama(sw1, 290, 90, izq, ["HTTP/HTTPS", "UDP", "DNS"])
rama(sw2, 820, 130, der, ["HTTP/HTTPS", "Interno", "TCP :5432", "HTTPS", "HTTPS", "HTTPS"])
xml = '<mxGraphModel><root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(C) + "</root></mxGraphModel>"
open("diagramas/red/red.drawio", "w").write('<mxfile><diagram name="Red">' + xml + "</diagram></mxfile>")
import json
cfg = json.dumps({"xml": xml, "toolbar": "", "nav": False, "highlight": "none", "lightbox": False})
open("diagramas/red/ver.html", "w").write('<!doctype html><html><body style="margin:0;background:#fff">'
    f'<div class="mxgraph" style="width:1300px" data-mxgraph="{html.escape(cfg)}"></div>'
    '<script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script></body></html>')
