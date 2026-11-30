# Genera archivos .mdj (StarUML) para los diagramas de casos de uso y de secuencia de SIGAH
import json, random, base64, os, re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"gen_diagramas.py")).read(); ns={}
exec(src[src.index("RF = {"):src.index("NAMES=")],ns); RF=ns["RF"]
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"staruml"); os.makedirs(os.path.join(OUT,"individuales"),exist_ok=True)
rnd=random.Random(2026); USED=set()
def nid():
    while True:
        s="AAAAAAF"+base64.b64encode(rnd.randbytes(9)).decode()[:12].replace("=","A")+"="
        if s not in USED: USED.add(s); return s
def ref(i): return {"$ref":i}
PART={"U":"Interfaz web (HTML5)","C":"Lógica de negocio (PHP)","D":"Base de datos (MySQL)","N":"Servicio de notificaciones","B":"Bitácora","L":"Laboratorio (RF-09)"}
def label(parent,text=None,visible=True,left=0,top=0,w=0,bold=False):
    d={"_type":"LabelView","_id":nid(),"_parent":ref(parent)}
    if not visible: d["visible"]=False
    d.update({"font":"Arial;13;1" if bold else "Arial;13;0","left":left,"top":top,"height":13})
    if w: d["width"]=w
    if text is not None: d["text"]=text
    return d
def name_compartment(parent,model,text,left,top,w,h):
    cid=nid(); l=[label(cid,None,False,left,top),label(cid,text,True,left+5,top+7,w-10,True),label(cid,None,False,left,top),label(cid,None,False,left,top)]
    return {"_type":"UMLNameCompartmentView","_id":cid,"_parent":ref(parent),"model":ref(model),"subViews":l,"font":"Arial;13;0","left":left,"top":top,"width":w,"height":h,
            "stereotypeLabel":ref(l[0]["_id"]),"nameLabel":ref(l[1]["_id"]),"namespaceLabel":ref(l[2]["_id"]),"propertyLabel":ref(l[3]["_id"])}
def node_view(tp,diag,model,text,left,top,w,h):
    vid=nid(); labs=[label(vid,None,False,left,top),label(vid,text,True,left+4,top+h//2-6,w-8,False),label(vid,None,False,left,top),label(vid,None,False,left,top)]
    return {"_type":tp,"_id":vid,"_parent":ref(diag),"model":ref(model),"subViews":labs,"font":"Arial;13;0","containerChangeable":True,"left":left,"top":top,"width":w,"height":h,
            "stereotypeLabel":ref(labs[0]["_id"]),"nameLabel":ref(labs[1]["_id"]),"namespaceLabel":ref(labs[2]["_id"]),"propertyLabel":ref(labs[3]["_id"])}
def edge_view(tp,diag,model,head,tail,points,stereo=False):
    vid=nid(); x,y=[int(v) for v in points.split(";")[0].split(":")]
    ls=[]
    for k,(vis,dist) in enumerate([(True,15),(stereo or None,30),(False,15)]):
        e={"_type":"EdgeLabelView","_id":nid(),"_parent":ref(vid),"model":ref(model)}
        if vis is False: e["visible"]=False
        elif vis is None: e["visible"]=None
        e.update({"font":"Arial;13;0","left":x,"top":y-15*(k+1),"height":13,"alpha":1.5707963267948966 if k<2 else -1.5707963267948966,"distance":dist,"hostEdge":ref(vid),"edgePosition":1}); ls.append(e)
    return {"_type":tp,"_id":vid,"_parent":ref(diag),"model":ref(model),"subViews":ls,"font":"Arial;13;0","head":ref(head),"tail":ref(tail),"lineStyle":1,"points":points,"showVisibility":True,
            "nameLabel":ref(ls[0]["_id"]),"stereotypeLabel":ref(ls[1]["_id"]),"propertyLabel":ref(ls[2]["_id"])}
def actors_of(s):
    if " (" in s: b,i=s.split(" (",1); return [b.strip()]+[x.strip() for x in i.rstrip(")").split("/")]
    return [x.strip() for x in s.split(" / ")]
def usecase_diagram(n,parent):
    a,uc,extras,_=RF[n]; did=nid(); D={"_type":"UMLUseCaseDiagram","_id":did,"_parent":ref(parent),"name":f"RF-{n:02d} {uc}","defaultDiagram":False,"ownedViews":[]}
    models=[]; acts=actors_of(a); mm=[]
    ucid=nid(); UC={"_type":"UMLUseCase","_id":ucid,"_parent":ref(parent),"name":f"RF-{n:02d} {uc}","ownedElements":[]}
    exm=[]; 
    for t,name in extras:
        e={"_type":"UMLUseCase","_id":nid(),"_parent":ref(parent),"name":name,"ownedElements":[]}; exm.append((t,e))
        rel={"_type":"UMLInclude" if t=="include" else "UMLExtend","_id":nid()}
        if t=="include": rel.update({"_parent":ref(ucid),"source":ref(ucid),"target":ref(e["_id"])}); UC["ownedElements"].append(rel)
        else: rel.update({"_parent":ref(e["_id"]),"source":ref(e["_id"]),"target":ref(ucid)}); e["ownedElements"].append(rel)
        e["_rel"]=rel
    amod=[]
    for an in acts:
        A={"_type":"UMLActor","_id":nid(),"_parent":ref(parent),"name":an}; amod.append(A)
    assoc=[]
    for A in amod:
        aid=nid(); assoc.append({"_type":"UMLAssociation","_id":aid,"_parent":ref(parent),"end1":{"_type":"UMLAssociationEnd","_id":nid(),"_parent":ref(aid),"reference":ref(A["_id"])},"end2":{"_type":"UMLAssociationEnd","_id":nid(),"_parent":ref(aid),"reference":ref(ucid)}})
    # vistas
    H=max(260,len(amod)*130,len(exm)*100+60); cy=40+H//2
    ucv=node_view("UMLUseCaseView",did,ucid,UC["name"],320,cy-35,240,70); views={}
    avs=[]
    for i,A in enumerate(amod):
        y=cy-((len(amod)-1)*130)//2+i*130-45; v=node_view("UMLActorView",did,A["_id"],A["name"],60,y,70,90); avs.append((A,v)); D["ownedViews"].append(v)
    D["ownedViews"].append(ucv)
    for i,(t,e) in enumerate(exm):
        y=cy-((len(exm)-1)*100)//2+i*100-30; v=node_view("UMLUseCaseView",did,e["_id"],e["name"],680,y,220,60); D["ownedViews"].append(v)
        rel=e.pop("_rel"); x1=560; y1=cy; x2=680; y2=y+30
        if t=="include": D["ownedViews"].append(edge_view("UMLIncludeView",did,rel["_id"],v["_id"],ucv["_id"],f"{x1}:{y1};{x2}:{y2}",True))
        else: D["ownedViews"].append(edge_view("UMLExtendView",did,rel["_id"],ucv["_id"],v["_id"],f"{x2}:{y2};{x1}:{y1}",True))
    for (A,v),asc in zip(avs,assoc):
        D["ownedViews"].append(edge_view("UMLAssociationView",did,asc["_id"],ucv["_id"],v["_id"],f"130:{v['top']+45};320:{cy}"))
    mm=amod+[UC]+[e for _,e in exm]+assoc
    return mm,D
def seq_diagram(n,parent):
    a,uc,_,steps=RF[n]; colid=nid(); inter_id=nid(); did=nid()
    used=[]
    for s in steps:
        for k in s[:2]:
            if k not in used: used.append(k)
    order=[k for k in ["A","L","U","C","N","B","D"] if k in used]
    col={"_type":"UMLCollaboration","_id":colid,"_parent":ref(parent),"name":f"RF-{n:02d} {uc}","ownedElements":[]}
    I={"_type":"UMLInteraction","_id":inter_id,"_parent":ref(colid),"name":f"Interaction RF-{n:02d}","participants":[],"messages":[],"ownedElements":[]}
    D={"_type":"UMLSequenceDiagram","_id":did,"_parent":ref(inter_id),"name":f"Secuencia RF-{n:02d} {uc}","defaultDiagram":False,"ownedViews":[]}
    I["ownedElements"].append(D); col["ownedElements"].append(I)
    X={k:110+i*200 for i,k in enumerate(order)}; LL={}; LV={}; LP={}
    top=40; ltop=top+45; bottom=ltop+len(steps)*46+80
    for k in order:
        nm=a if k=="A" else PART[k]
        L={"_type":"UMLLifeline","_id":nid(),"_parent":ref(inter_id),"name":nm}; I["participants"].append(L); LL[k]=L
        vid=nid(); lpid=nid(); w=150; left=X[k]-w//2
        comp=name_compartment(vid,L["_id"],nm,left,top,w,40)
        lp={"_type":"UMLLinePartView","_id":lpid,"_parent":ref(vid),"model":ref(L["_id"]),"font":"Arial;13;0","left":X[k],"top":top+40,"width":1,"height":bottom-top-40}
        v={"_type":"UMLSeqLifelineView","_id":vid,"_parent":ref(did),"model":ref(L["_id"]),"subViews":[comp,lp],"font":"Arial;13;0","containerChangeable":True,"left":left,"top":top,"width":w,"height":bottom-top,"nameCompartment":ref(comp["_id"]),"linePart":ref(lpid)}
        D["ownedViews"].append(v); LV[k]=v; LP[k]=lpid
    for i,s in enumerate(steps):
        f,t,txt=s[0],s[1],s[2]; ret=len(s)>3; y=ltop+30+i*46
        M={"_type":"UMLMessage","_id":nid(),"_parent":ref(inter_id),"name":txt,"source":ref(LL[f]["_id"]),"target":ref(LL[t]["_id"]),"messageSort":"reply" if ret else "synchCall"}
        I["messages"].append(M)
        if f==t: pts=f"{X[f]}:{y};{X[f]+45}:{y};{X[f]+45}:{y+20};{X[f]}:{y+20}"
        else: pts=f"{X[f]}:{y};{X[t]}:{y}"
        D["ownedViews"].append(edge_view("UMLSeqMessageView",did,M["_id"],LP[t],LP[f],pts))
    return [col],D
def project(kind,nums,name):
    pid=nid(); mid=nid(); P={"_type":"Project","_id":pid,"name":name,"ownedElements":[]}
    M={"_type":"UMLModel","_id":mid,"_parent":ref(pid),"name":"Model","ownedElements":[]}; P["ownedElements"].append(M)
    for n in nums:
        if kind=="cu": els,D=usecase_diagram(n,mid); M["ownedElements"]+=els; M["ownedElements"].append(D)
        else: els,D=seq_diagram(n,mid); M["ownedElements"]+=els
    first=True
    return P
def fix_defaults(P):
    # marca el primer diagrama como predeterminado
    def walk(o):
        if isinstance(o,dict):
            if o.get("_type") in("UMLUseCaseDiagram","UMLSequenceDiagram"): 
                if not walk.done: o["defaultDiagram"]=True; walk.done=True
            [walk(v) for v in o.values()]
        elif isinstance(o,list): [walk(v) for v in o]
    walk.done=False; walk(P)
def save(P,path): fix_defaults(P); json.dump(P,open(path,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
save(project("cu",range(1,19),"SIGAH - Casos de uso"),os.path.join(OUT,"SIGAH_CasosDeUso_RF01-RF18.mdj"))
save(project("sec",range(1,19),"SIGAH - Secuencia"),os.path.join(OUT,"SIGAH_Secuencia_RF01-RF18.mdj"))
for n in range(1,19):
    save(project("cu",[n],f"SIGAH CU RF-{n:02d}"),os.path.join(OUT,"individuales",f"CU_RF{n:02d}.mdj"))
    save(project("sec",[n],f"SIGAH SEC RF-{n:02d}"),os.path.join(OUT,"individuales",f"SEC_RF{n:02d}.mdj"))
print(len(os.listdir(OUT)),len(os.listdir(os.path.join(OUT,"individuales"))))
