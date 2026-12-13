"""R1 engineering review booklet and purchase register, regenerated from the BOM and Blender views."""
import csv,json,math,sys,re
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import A4,landscape
import pymupdf
root=Path(__file__).resolve().parent
read=lambda f:list(csv.DictReader((root/'register'/f).open(encoding='utf-8-sig')))
bom=read('01_BOM.csv')
ids={p['id']:p['page'] for p in json.loads((root/sys.argv[1]/'drawings.json').read_text())['pages']}
for key,n in [('Body','segoeui'),('Bold','segoeuib'),('Mono','consola'),('Light','segoeuil')]:
    fonts.registerFont(TTFont(key,'C:/Windows/Fonts/'+n+'.ttf'))
W,H=landscape(A4)
c=canvas.Canvas(str(root/'R1-Review.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Open Dedica / Sedef 02 / R1 engineering review')
c.setAuthor('Open Dedica')
ink='#15312F'; accent='#067366';quiet='#496461';line='#C2D1CC';alert='#A13F20';paper='#F7F8F4';pale='#E7EFEB'
def rect(x,y,w,h,bg):
    c.setFillColor(color(bg));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def text(x,y,s,sz=11,f='Body',col=ink,w=None,right=False):
    if w:
        sz=min(sz,sz*w/max(1,fonts.stringWidth(s,f,sz)))
        assert sz>=7.2,(s,sz)
    c.setFont(f,sz);c.setFillColor(color(col))
    (c.drawRightString if right else c.drawString)(x,H-y,s)
def para(x,y,s,w,sz=11,leading=15,col=quiet):
    for l in simpleSplit(s,'Body',sz,w):
        text(x,y,l,sz,'Body',col)
        y+=leading
    return y
def start(ch,title):
    n=c.getPageNumber(); c.bookmarkPage(str(n));c.addOutlineEntry(title,str(n))
    rect(0,0,W,H,paper)
    text(35,33,'OPEN DEDICA     /     SEDEF 02',10,'Bold',accent)
    text(254,33,ch,9.6,'Mono',quiet)
    text(W-35,33,'R1     •     REVIEW HOLD',10,'Bold',alert,right=True)
    rect(35,46,W-70,.8,line)
    text(35,83,title,27,'Bold',ink,745)
    rect(35,553,W-70,.8,line)
    text(35,574,'1–10 units     /     OD-000 references     /     Dry, disconnected fit review     /     No production release',9,'Body',quiet)
    text(W-35,574,f'SD 02   /   R1      {n:02d}',10,'Mono',ink,right=True)
def plate(seq,name,title,sub,tag,blocks,gate):
    start('ASSEMBLY REVIEW     /     '+seq,title)
    rect(35,105,362,406,pale)
    c.drawImage(str(root/'run3'/(name+'.png')),35,H-479,362,362,mask='auto')
    text(51,495,tag,9.4,'Mono',accent,330)
    text(35,530,'Illustrative finish colours. Selected components hidden for clarity.',9,'Body',quiet,366)
    text(425,118,sub,10.5,'Bold',accent,382)
    y=149
    for lab,p in blocks:
        text(425,y,lab,13,'Bold',ink,379)
        y=para(425,y+19,p,378,10.7,14.3)+14
    assert y-15<463,(seq,y)
    rect(423,466,382,71,'#F4E7DE')
    text(436,484,'OPEN DECISION',9,'Bold',alert)
    y=para(436,502,gate,354,10.25,13.2,ink)
    assert y<551,y
    c.showPage()
plate('01','Frame','Frame and load path','A3   12–21, 27–35    /    M01–M04   •   F01–F11','S05    /    S11–S13    /    REAR MODULES',[
('Scope of this issue','The complete neutral assembly has 145 bodies. The native NX master and static assembly contain 144. The STEP reader in NX skipped the OD-H24 flowmeter. Use the grouped STEP for the meter interface.'),
('01   Establish the base','Use S05 upper face Y1.5, X0 and rear edge Z−195. Trial the two S11 feet at X ±68. The right post receives the valve. Four F05 screws enter from below through S04 access bores. Check rocking and diagonal error.'),
('02   Keep service access','Bench-fit the carrier, bridge and post subassembly. Check that it can enter the open mantle with the pump and heater fixtures present. Trial the insertion sequence before adhesive, inserts or final surface treatment.'),
('03   Close last','Six insert seats in S01 link the lower stack and rear crown. Two 30 mm M02 tubes seat the front lid on S12. Check S02 at its 1.2 mm installed thickness.')],
'Release requires proof of the installation path and tool access, insert pull-out and a loaded frame test. The NX assembly is fixed at the measured pose.')
plate('02','Pump','Pump cradle and isolation','A3   47–50    /    T06–T11   •   F11   •   OD-H01','OD-H01    /    SPLIT SADDLE AT X25.475',[
('04   Machine the mounting set','Reference the base of T06 on the deck. Finish bore the two ribs and the T09 yoke on a common Ø53.3 axis. Keep the X25.475 tower centre. Check the 4 mm base on the four F11 seats.'),
('05   Fit the elastomer segments','T07 is 38 mm wide. T08 spans 8 mm. Both carry the Ø47.3 coil on a nominal 3 mm wall. Locate off Y43.075 and Z−84.025. The donor shaft and coil axes differ.'),
('06   Review clamp reach','T10 and T11 bear on the Ø6 counterbore floors. Their nominal grip is 8.35 mm with 7.65 mm in the towers. Verify the inner thread and the available bottom margin on a cut coupon.'),
('07   Inspect the assembly','Check terminal clearance, hose exit and restraint in both X directions. Record coil diameter and pad contact. Repeat with actual stiffness and measured travel.')],
'The CAD model leaves about 0.45 mm between the pump and the rigid cradle at the closest point. Dynamic clearance, axial restraint and preload remain open.')
plate('03','Hydraulics','Heater support and rear service space','A3   44–46    /    T01–T05   •   F10   •   OD-H11','T01    /    T02 + T03    /    V06 REAR SHELF',[
('08   Develop and form T01','Use the provisional blank and a shop bend coupon. Form one 90° return with 2.5 mm inside radius on 3 mm stock. Check springback before transferring functional hole locations to production.'),
('09   Check the heater datums','Reference the web front at Z−127.495. The left sleeve spans 10.10 mm and the right 37.70 mm. Check square, flush seating at S1 and S2. Keep both service openings accessible.'),
('10   Identify the retainers','T04 and T05 show gauge envelopes Ø2.5 × 19 and Ø3 × 45. Obtain the actual OD-F16 thread, lead-in, head and allowable depth. Recheck the asymmetric S1 throat against the selected hardware.'),
('11   Review all heat paths','The nominal web gap is 10.10 mm and the shelf gap is 7.10 mm. Inspect access for OD-H16 through H19 and the actual protected heater harness. These items still require integration.')],
'T04 has about 0.05 mm minimum nominal clearance. The gauge cannot authorize an OEM screw substitution. No thermoblock screw is included in the order roll-up.')
plate('04','Meter','Valve fork and flowmeter shelf','A3   51–55    /    V01–V14   •   OD-H22   •   OD-H24','TWO SEPARATE MOUNTS    /    DONOR POSES',[
('12   Offer the valve fork','V01 seats against the right post at X73. V04 and V05 enter at Y114 and 141 on Z−53. Inspect both valve ears on the Y130.5965 contact plane. Check V02/V03 for interference with the stem.'),
('13   Set the shelf datum','Align V06 to T01 using two V07/V08 points at Y169.5. The nominal screw tip is flush. Form the shelf before machining the Ø28.8 pocket, 0.85 deep. Inspect both offset pin clearances individually.'),
('14   Keep the meter free','V09 and V10 establish 19.9 mm above the ledge. Keep the short ends of the tabs outward. Inspect contact at Y224.165. The meter appears in the neutral assembly. Check inlet and outlet reach physically.'),
('15   Validate hardware','V13 and V14 have only 2 mm nominal engagement. Confirm availability and strength. The mounting tabs need a controlled contact load and the shelf needs a bend test.')],
'Prove locator freedom, vibratory retention and tube access at both mounts. The two V07/V08 positions have no nominal tip margin.')
plate('05','Electronics','Power PCB and separation','A3   02–05    /    E01–E04   •   OD-E01   •   F08','REAR VIEW    /    E03 DIVIDER REMOVED',[
('16   Identify the donor','OD-E01 is the power board. E01_Cradle is its carrier. The package moved 4 mm rearward. Compare the actual 1.562 mm board and the component overhang to the installed scan.'),
('17   Measure each boss','Check the four pads at Z−34.588, 2.788 mm above the pocket floor. H1/H2 take M3 envelopes. H5/H6 are small openings with unknown purpose. Leave the latter unloaded pending confirmation.'),
('18   Review threaded depth','The 6 mm screw envelopes leave 0.312 mm in the blind 4.75 mm seats. Confirm drill access and runout on a coupon. Consider shorter screws or revised bosses after testing retention.'),
('19   Fit the divider','Offer E03 at Z−62 to −63.6. Check the four M2.5 positions, side fasteners, connector and harness exits. The open lower edge still needs a drainage, ingress and electrical separation design.')],
'Use a dummy board. There is no electrical release, wiring design, insulation classification or proven liquid barrier for this arrangement.')
plate('06','Bridge','Brew group and front controls','A3   06–10, 27–40    /    S11–S18   •   E05–E12','S13    /    FOUR FIXINGS AT X ±44, Z −12 AND 76',[
('20   Locate the group','S13 uses four Ø3.4 holes on an 88 mm square about X0 Z32. The four F09 screws have 4 mm nominal reach into M03. Verify insert pull-out and joint loads on the actual OD-G01 revision.'),
('21   Try the front coupon','E05 replaces the interfering OD-E02 scan for geometry only. Seat it with two 5 mm sleeves at X ±43, Y208. Confirm datum-to-button alignment and verify that each plunger can return independently.'),
('22   Check the trim and keys','Check S16 running clearance, E10 retention and S18 lens alignment before selecting bonds. Assess removal access. No allowance is assigned for tolerance accumulation in the contact stack.'),
('23   Check locked travel','Sampled handle rotation from −55° to 0° cleared in 5° steps. The model intersects OD-G01 at +5° and +10°. Validate a positive end stop and the axial engagement path separately.')],
'OD-G01 needs structural and pressure qualification. The front card has no circuitry or production electrical files. Confirm compatibility before proceeding.')
def tab(title,chapter,cols,rows,height,top=128):
    start(chapter,title)
    rect(35,top-25,W-70,24,ink)
    for x,t,w in cols:text(x,top-9,t,9,'Bold','#FFFFFF',w)
    for i,row in enumerate(rows):
        y=top+i*height
        if i%2==0:rect(35,y,W-70,height,pale)
        for j,(txt,(x,head,w)) in enumerate(zip(row,cols)):
            text(x,y+height*.65,str(txt),9.6,'Mono' if j==0 else 'Body',ink,w)
    assert top+len(rows)*height<=540
    c.showPage()
cols=[(42,'LINE',105),(156,'DESCRIPTION',176),(342,'PER SET',41),(394,'10 SETS',40),(446,'CLASS',93),(552,'MATERIAL CANDIDATE',194),(755,'SHEET',41)]
for i in range(0,len(bom),20):
    rows=[]
    for r in bom[i:i+20]:
        a=r['line'];lab=r['description']
        if a=='OD-G01':lab='Group housing, load test pending'
        if a=='OD-H11':lab='Generator and connector'
        if a=='OD-G10':lab='Portafilter assembly'
        if a=='OD-H01':lab='Pump, verify donor revision'
        if a=='OD-E01':lab='Power board, donor path'
        if a=='OD-G04':lab='Brewing gasket support'
        if a=='OD-H22':lab='Three-way valve'
        rows.append([a,lab,r['qty_per_set'],r['qty_10_sets'],r['class'],r['material_candidate'],ids.get(r['drawing_id'],'–')])
    tab('Mechanical BOM   /   '+str(1+i//20).zfill(2),'OCCURRENCE COUNTS    /    NO ORDER AUTHORITY',cols,rows,20.3)
cols=[(43,'CAP SIZE',143),(198,'1 SET',60),(277,'10 SETS',60),(345,'JOINT SERIES',448)]
rows=[]
for row in read('05_Fasteners.csv'):
    fam=sorted(set(re.split('_',k)[0] for k in row['occurrences'].split(' / ')))
    rows.append([row['nominal_item'],row['qty_1'],row['qty_10'],'  /  '.join(fam)])
tab('Screw envelopes   /   57 positions','EXCLUDES T04 AND T05    /    HOLD H5 + H6',cols,rows,33)
c.save()
doc=pymupdf.open(root/'R1-Review.pdf')
for page in doc:
    assert 'REVIEW HOLD' in page.get_text()
    page.get_pixmap(matrix=pymupdf.Matrix(.86,.86)).save(root/('page_%02d.png'%(page.number+1)))
print(len(doc),'pages')
