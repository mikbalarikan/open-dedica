"""KARDAG D12. Machine frame, positive Y up. Dry assembly trials only.

No exports or shape generation on import. Local numeric construction allowances
are provisional, see ENCLOSURE.md. Purchased interfaces are clearance proxies.
"""
from pathlib import Path
from math import cos, sin, sqrt, pi, radians, tan, hypot
import re
import xml.etree.ElementTree as ET
from build123d import Solid, Wire, Edge, Face, Plane, Axis

X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def block(x,X1,y,Y1,z,Z1):
    return Solid.make_box(X1-x,Y1-y,Z1-z,Plane(origin=(x,y,z)))

def cyl(x,y,z,axis,r,h):
    return Solid.make_cylinder(r,h,Plane(origin=(x,y,z),z_dir=axis))

def prism(points,v):
    return Solid.extrude(Face(Wire.make_polygon(points, close=True)),v)

def xz(p,y,h):
    return prism([(x,y,z) for x,z in p],(0,h,0))

def xy(p,z,h):
    return prism([(x,y,z) for x,y in p],(0,0,h))

def yz(p,x,h):
    return prism([(x,y,z) for y,z in p],(h,0,0))

def one(shape):
    solids=shape.solids()
    if len(solids)!=1:
        raise ValueError(f"Expected one continuous solid, got {len(solids)}")
    return solids[0]

def join(a,*b):
    return one(a.fuse(*b).clean())

def cut(a,*b):
    return one(a.cut(*b).clean())

def round_line(s,r,start,end):
    """Locate the complete straight edge by machine datums, never by order."""
    target=tuple((a+b)/2 for a,b in zip(start,end))
    length=hypot(*(b-a for a,b in zip(start,end)))
    edges=[edge for edge in s.edges() if abs(edge.length-length)<1e-6
           and hypot(*(c-a for c,a in zip(edge.center(),target)))<1e-6]
    if len(edges)!=1:
        raise ValueError(f"Expected one wipe edge at {target}, got {len(edges)}")
    return one(s.fillet(r,edges))

def ring(x,u,y,v,z,w,t):
    return cut(block(x,u,y,v,z,w),block(x-1,u+1,y+t,v-t,z+t,w-t))

def revolved(profile,origin,axis):
    # Profile pairs are (radius, distance along positive axis from origin).
    ox,oy,oz=origin
    wire=Wire.make_polygon([(ox+r,oy+axis[1]*a,oz+axis[2]*a) for r,a in profile],close=True)
    return Solid.revolve(Face(wire),360,Axis(origin,axis))

def hex_wire(x,y,z,af):
    r=af/sqrt(3)
    return Wire.make_polygon([(x+r*cos(i*pi/3),y,z+r*sin(i*pi/3)) for i in range(6)],close=True)

def reflected(s,sign):
    return one(s.mirror(Plane.YZ)) if sign<0 else s

def feet(p):
    for side in [-1,1]:
        for z in p['z']:
            yield ('L' if side<0 else 'R')+('F' if z>0 else 'R'),side*p['x_abs'],z

def support(code,p,log):
    out=[]
    for label,x,z in feet(p):
        r=p['diameter']/2
        if code=='TC-C38':
            log('revolve',label+' insulating sleeve, plain bore and 0.25 edge breaks')
            t=p['bore_d']/2
            h=p['height']
            shape=revolved([(t,0),(r-.25,0),(r,.25),(r,h-.25),(r-.25,h),(t,h)],(x,p['bottom_y'],z),Y)
        elif code=='TC-F22':
            log('revolve',label+' M3 clearance model with tapered tip and low button head')
            a=p['screw_length']
            h=p['head_seat_y']
            shape=revolved([(0,-a),(r-.25,-a),(r,.25-a),(r,0),(2.85,0),(2.85,.45),
                           (2.45,1.15),(1.8,1.65),(0,1.65)],(x,h,z),Y)
            log('cut',label+' nominal 2 mm AF hex key pocket')
            shape=cut(shape,Solid.extrude(Face(hex_wire(x,h+.65,z,2)),(0,1.2,0)))
        else:
            log('revolve',label+' TPU puck, two rim chamfers, coaxial M3 clearance')
            h=p['height']
            lo=p['top_y']-h
            t=p['bore_d']/2
            shape=revolved([(t,0),(r-1,0),(r,1),(r,h-.5),(r-.29,h),(t,h)],(x,lo,z),Y)
            log('loft',label+' hex nut pocket with 0.5 × 45 deg entry')
            a=p['pocket_af']
            socket=Solid.make_loft([hex_wire(x,lo-.1,z,a+1.2),hex_wire(x,lo+.5,z,a),
                         hex_wire(x,p['top_y']-p['seat_depth'],z,a)],ruled=True)
            shape=cut(shape,socket)
        out.append((label,shape))
    return out

def rear(p,log):
    z0,z1=p['wall_z']
    log('extrude','Rear 3 mm web, flanges, four triangular gussets and top ledge')
    s=block(*p['wall_x'],*p['wall_y'],z0,z1)
    a,b=p['flange_x_abs']
    fl=block(a,b,*p['flange_y'],*p['flange_z'])
    parts=[block(*p['ledge_x'],*p['ledge_y'],*p['ledge_z'])]
    for sign in [-1,1]:
        parts.append(reflected(fl,sign))
        for x,h in [(a,30),(b-4,18)]:
            parts.append(reflected(yz([(4,z1),(4,z1+16),(4+h,z1)],x,4),sign))
        x=p['lid_socket_abs_x']*sign
        parts.append(block(x-6,x+6,203,p['ledge_y'][0],*p['ledge_z']))
    s=join(s,*parts)
    log('hole','Two blind insert bores, four flange holes, three rear pass-throughs')
    holes=[cyl(x,-1,p['flange_axis_z'],Y,p['flange_d']/2,6) for x in p['flange_axis_x']]
    holes.extend(cyl(i*p['lid_socket_abs_x'],p['ledge_y'][1]-p['socket_depth'],p['lid_socket_z'],Y,
                 p['socket_d']/2,p['socket_depth']+1) for i in [-1,1])
    holes.extend(cyl(x,p['entry_y'],z0-1,Z,p['entry_d']/2,z1-z0+2) for x in p['entry_x'])
    log('pattern','Five rounded slots in rear dry bay only')
    r=p['vent_width']/2
    a,b=p['vent_y']
    for x in p['vent_x']:
        holes.append(join(block(x-r,x+r,a+r,b-r,z0-1,z1+1),
            cyl(x,a+r,z0-1,Z,r,z1-z0+2),cyl(x,b-r,z0-1,Z,r,z1-z0+2)))
    return cut(s,*holes)

def side(p,log):
    # Positive X prototype, mirrored after asymmetric relief on the left.
    x,t=p['wall_abs_x']
    xo=p['outer_limit_abs_x']
    z0,ze=p['z']
    y0,y1=p['y']
    sf=p['sign_x']
    zedge=lambda a:ze-(a-t)*sqrt(3)
    log('extrude','Service wall, front return following 60 degree bevel, rear end and skin')
    core=block(x,t,y0,y1,z0,ze)
    # Hollow side cavities separated from the plate bearing face. Exterior skin
    # sits outside the C01 perimeter, joined on the two returns and at the rail.
    shell=xz([(t,z0),(xo,z0),(xo,zedge(xo)),(t,ze)],y0,y1-y0)
    # With the outer face on the bed, the closing inner face bridges between
    # Z-running webs along Y. The last cell trims to the available height.
    pitch=p.get('bridge_pitch_y',12)
    width=p.get('bridge_width_y',1.2)
    if not 0<width<pitch:raise ValueError("Bridge web must fit within pitch")
    log('pattern',f'Longitudinal internal webs, Y pitch {pitch}, width {width}')
    cavities=[]
    offset=y0+3
    while offset<y1-3:
        span=min(pitch-width,y1-3-offset)
        cavities.append(xz([(t-1,z0+3),(xo-3,z0+3),(xo-3,zedge(xo-3)-6),
                          (t-1,zedge(t-1)-6)],offset,span))
        offset+=pitch
    shell=cut(shell,*cavities)
    s=join(core,shell)
    log('extrude','Upper rail and sloping lid locator lip')
    l,h=p['rail_abs_x']
    za,zb=p['rail_z']
    s=join(s,block(l,h,*p['rail_y'],za,zb),xy([(l,y1),(p['lip_tip_abs_x'],y1),
           (l,p['lip_peak_y'])],za,zb-za))
    log('hole','Three retained side holes and cylindrical recessed driver throats')
    for z in p['axis_z']:
        y=p['axis_y']
        s=join(s,cyl(t,y,z,X,6.6,xo-t))
        s=cut(s,cyl(x-1,y,z,X,p['axis_d']/2,xo-x+2),
                cyl(t,y,z,X,p['service_d']/2+.35,xo-t+1))
    if sf<0:
        log('cut','Relief over C07, open below')
        s=cut(s,block(x-1,x+p['relief_depth'],*p['relief_y'],*p['relief_z']))
        log('mirror','Left wall into machine frame')
        return reflected(s,sf)
    log('cut','Right cartridge aperture and stepped gasket shoulder')
    a,b=p['control_y']
    c,d=p['control_z']
    land=p['local_wall_x'][0]-.8
    s=join(s,block(t,xo,a-3,b+3,c-3,d+3))
    return cut(s,block(x-1,xo+1,a+2,b-2,c+2,d-2),
                 block(land,xo+1,a-.30,b+.30,c-.30,d+.30))

def pier(p,log):
    left=p['pier_x'][0]<0
    x=min(abs(u) for u in p['pier_x'])
    y0,y1=p['y']
    za,zb=p['skin_z']
    start=p['shoulder_start_abs_x']
    edge=start+p['shoulder_run_x']
    front=p['shoulder_front_z']
    run=p['shoulder_run_x']*tan(radians(p['shoulder_deg']))
    log('extrude','3 mm reveal with full-height angular shoulder and stepped return')
    s=xz([(x,za),(start,za),(edge,za-run),(edge,front-run),(start,front),
          (start-3,zb),(x,zb)],y0,y1-y0)
    t=p['rib_t']
    zf=p['rib_z'][0]
    if left:
        step=abs(p['step_x'])
        level=p['step_y']
        s=cut(s,block(x-1,step,-1,level,zf-1,front+1))
        log('extrude','Lower, upper and horizontal slot ribs')
        ribs=[block(step,step+t,0,level+t,zf,za),block(x,x+t,level,191,zf,za),
              block(x+t,step,level,level+t,zf,za)]
    else:
        log('extrude','Continuous return, respecting the steam reservation')
        ribs=[block(x,x+t,0,191,zf,za)]
    a,b=p['flange_abs_x']
    log('extrude','Foot flange with two triangular gussets')
    s=join(s,*ribs,block(a,b,*p['flange_y'],*p['flange_z']),
           *[yz([(4,za),(4,za-16),(34,za)],u,4) for u in (a,b-4)])
    log('hole','Two vertical openings to plate heat sets')
    s=cut(s,*[cyl(abs(u),-1,p['holes_z'],Y,p['d']/2,6) for u in p['holes_x']])
    log('fillet','Round external vertical shoulder edge, preserve crest and seam lands')
    s=round_line(s,p.get('wipe_radius',.8),(edge,y0,front-run),(edge,y1,front-run))
    if left:log('mirror','Left pier to negative X')
    return reflected(s,-1 if left else 1)

def roof(p,log):
    lim=p['outer_x'][1]
    rear,front=p['outer_z']
    low,top=p['skin_y']
    y=p['seat_y']
    t=p['skirt_t']
    lip=p['inner_skirt_abs_x']
    log('extrude','Continuous top with clipped rear corners and matching portal shoulders')
    outline=[(-lim+8,rear),(lim-8,rear),(lim,rear+8),(lim,front-12*sqrt(3)),
             (lim-12,front),(-lim+12,front),(-lim,front-12*sqrt(3)),(-lim,rear+8)]
    s=xz(outline,low,top-low)
    log('extrude','Rear skirt, side location lips and dry outer returns to front split')
    rail=xz([(lip,rear),(lim-8,rear),(lim,rear+8),(lim,75),(lim-t,75),
            (lim-t,rear+9.5),(lip+t,rear+4.5),(lip+t,75),(lip,75)],y,low-y)
    s=join(s,rail,reflected(rail,-1),block(-lip,lip,y,low,rear,rear+t))
    r=p['column_d']/2
    thick=p['rib_t']
    log('pattern','Four columns with paired shear webs and two carrier rest pads')
    axes=list(zip(p['axes_x'],p['axes_z']))
    for x,z in axes:
        ribs=[block(x-16,x+16,low-10,low,z-thick/2,z+thick/2)]
        if z<rear+20:
            ribs.append(block(x-thick/2,x+thick/2,y,low,rear+t,z))
        s=join(s,cyl(x,y,z,Y,r,low-y),*ribs)
    s=join(s,*[cyl(x,p['pad_low_y'],p['pad_z'],Y,p['pad_d']/2,low-p['pad_low_y'])
               for x in (-p['pad_x_abs'],p['pad_x_abs'])])
    log('hole','Ø3.4 mounting holes and counterbores from above to seat floors')
    for x,z in axes:
        s=cut(s,cyl(x,y-1,z,Y,p['hole_d']/2,top-y+2),
            cyl(x,p['well_floor_y'],z,Y,p['well_d']/2,top-p['well_floor_y']+1))
    log('cut','Closed pilot seats under skin, left reference and right longitudinal float')
    slot=join(cyl(79,low-.1,90,Y,2.25,1.4),cyl(81,low-.1,90,Y,2.25,1.4),
         block(79,81,low-.1,low+1.3,87.75,92.25))
    return cut(s,cyl(-80,low-.1,90,Y,2.25,1.4),slot)

def lintel(p,log):
    x=p['x'][1]
    a=p['y_gross'][0]
    t=p['skin_under_y']
    b,z=p['z']
    inner,seat=p['backing_z']
    d=z-12*sqrt(3)
    log('extrude','Folded lintel section with angled outer returns and internal skirt clearances')
    cheek=xz([(117,b),(x,b),(x,d),(x-12,z),(110,z),(110,inner),(116,inner),
              (121,inner-5*sqrt(3)),(121,83),(117,83)],a,t-a)
    s=join(block(-110,110,a,t,inner,z),cheek,reflected(cheek,-1))
    log('cut','Relieve lip bands to avoid intrusion above the side wedges')
    for side_sign in (-1,1):
        clearance=block(*p['lip_clear_abs_x'],*p['lip_clear_y'],*p['lip_clear_z'])
        s=cut(s,reflected(clearance,side_sign))
    log('extrude','Rear-facing locator ledges with alignment pegs under intact roof')
    for u in [-80,80]:
        s=join(s,block(u-6,u+6,t-3,t,85,inner),cyl(u,t,90,Y,2,1))
    log('cut','Set badge into continuous 3 mm backing and relieve dry edge fasteners')
    l,r=p['badge_x']
    lo,hi=p['badge_y']
    mid=(lo+hi)/2
    s=cut(s,block(l-.25,r+.25,lo-.2,hi+.2,seat,z+1))
    for u in [l-1.75,r+1.75]:
        s=cut(s,block(u-1.75,u+1.75,mid-4.25,mid+4.25,seat,z+1),
             cyl(u,mid,95,Z,.9,5.5))
    return s

def badge(p,log):
    x,y=p['centre_xy']
    half=p['body_w']/2
    h=p['body_h']/2
    z=p['body_z'][0]
    log('extrude','KARDAG removable plaque from local centre')
    s=block(x-half,x+half,y-h,y+h,z,z+p['body_t'])
    # The optical master has three M A L... Z islands. The circular corner
    # is constructed through its sagitta at the midpoint, with no polygonisation.
    path=Path(__file__).resolve().parents[1]/'concept/kardag/symbol-emboss-14mm.svg'
    d=ET.parse(path).getroot().find('{*}path').attrib['d']
    scale=p['symbol_w']/p['source_viewbox'][0]
    def project(u,v):
        return (x+(u-p['source_viewbox'][0]/2)*scale,
                y+(p['source_viewbox'][1]/2-v)*scale,z+p['body_t'])
    islands=[]
    for part in re.findall('M([^Z]+)',d):
        vals=list(map(float,re.findall(r'[0-9.]+',part)))
        u,v,r,ry,rotation,large,sweep,b,c,*tail=vals
        assert r==ry and (rotation,large,sweep)==(0,0,1)
        dx,dy=b-u,c-v
        length=hypot(dx,dy)
        offset=(r-sqrt(r*r-length**2/4))/length
        mid=project((u+b)/2+dy*offset,(v+c)/2-dx*offset)
        start=project(u,v)
        arc=Edge.make_three_point_arc(start,mid,project(b,c))
        points=[project(b,c)]+[project(i,j) for i,j in zip(tail[::2],tail[1::2])]+[start]
        wire=Wire([arc]+[Edge.make_line(i,j) for i,j in zip(points,points[1:])])
        log('extrude','Original optical SVG island, exact arc and straight segments')
        islands.append(Solid.extrude(Face(wire),(0,0,p['relief'])))
    assert len(islands)==3
    return join(s,*islands)

def carrier(p,log):
    x0,x1=p['wall_x']
    log('extrude','Dry cartridge face, 3 mm retained wall normal to X')
    s=block(x0,x1,*p['y'],*p['z'])
    log('hole','Three measured, staggered through apertures')
    s=cut(s,*[cyl(x0-1,y,z,X,p['button_d']/2,x1-x0+2)
           for y,z in zip(p['button_y'],p['button_z'])])
    lo=p['boss_x'][0]
    for i,(y,z) in enumerate(zip(p['boss_y'],p['boss_z'])):
        log('extrude','Cylindrical board boss at original fixing axis')
        boss=cyl(lo,y,z,X,p['boss_d']/2,x0-lo)
        log('cut','Individual eccentric collar relief to measured end')
        log('hole','Blind insert pocket from board contact face')
        boss=cut(boss,cyl(lo-1,p['relief_y'][i],p['relief_z'][i],X,
                         p['relief_r'][i],p['relief_end_x']-lo+1),
                      cyl(lo-1,y,z,X,p['socket_d']/2,1+p['socket_depth']))
        s=join(s,boss)
    return s

def build(code,p,log):
    """One installed coordinate solid per suffix. No STEP writing here."""
    if code in ('TC-C15','TC-C38','TC-F22'):
        return support(code,p,log)
    if code=='TC-C11': s=rear(p,log)
    elif code in ('TC-C12','TC-C13'):s=side(p,log)
    elif code in ('TC-C17','TC-C18'):s=pier(p,log)
    elif code=='TC-C14':
        log('revolve','Stepped cord-entry and strain-relief purchasing proxy')
        x,y=p['axis_xy']
        a,b=p['wall_z']
        t=b-a
        r=p['entry_d']/2-.25
        u=p['legacy_cord_d']/2
        s=revolved([(u,-2),(9.5,-2),(10,-1.5),(10,0),(r,0),(r,t+.1),
                    (7.5,t+.1),(7.5,t+2),(6.2,t+3),(6.2,t+7),(u,t+7)],(x,y,a),Z)
    elif code=='TC-C19':
        x=p['outer_abs_x']
        a,b=p['y']
        z=p['rear_shell_limit_z']
        u=p['side_start_z']
        log('extrude','Reversible angular corner cap with backed rear lip')
        s=xz([(114,z),(x-8,z),(x,z+8),(x,u),(117,u),(117,z+3),
              (114,z+3)],a,b-a)
        log('mirror','Second rear corner')
        return [('L',reflected(s,-1)),('R',s)]
    elif code=='TC-C28':s=badge(p,log)
    elif code=='TC-C31':s=roof(p,log)
    elif code=='TC-C32':s=lintel(p,log)
    elif code=='TC-C33':
        log('extrude','L-section header with single shared return across the reveal')
        a,b=p['x']
        z0,z1=p['skin_z']
        y0,y1=p['y']
        f=p['rib_z'][0]
        g=p['rib_y'][1]
        s=yz([(y0,f),(g,f),(g,z0),(y1,z0),(y1,z1),(y0,z1)],a,b-a)
        log('fillet','Round lower front wipe edge across aperture, leave warning face flat')
        s=round_line(s,p.get('wipe_radius',.8),(a,y0,z1),(b,y0,z1))
    elif code=='TC-C34':s=carrier(p,log)
    elif code=='TC-C35':
        log('shell','Insulating guard purchasing proxy, open to carrier and connector throat')
        lo=p['board_min_x']-5
        a=p['board_y'][0]-4
        b=p['switch_y'][1]-1
        c=p['switch_z'][0]-2
        d=p['board_z'][1]+4
        s=cut(block(lo,117,a,b,c,d),block(lo+2,118,a+2,b-2,c+2,d-2),
              block(90,110,a-1,a+3,-135,-119))
    elif code=='TC-F17':
        log('extrude','Removable edge latch and stem purchasing proxy')
        mid=sum(p['carrier_y'])/2
        x=p['carrier_x'][1]
        z=p['carrier_z'][0]
        s=join(block(x+.5,x+3,mid-4,mid+4,z,z+2.55),
               block(x-1.5,x+.5,mid-4,mid+4,z+2.05,z+2.55),
               cyl(x+1.75,mid,z-1.7,Z,.8,1.7))
        log('mirror','Complementary edge retention')
        return [('L',reflected(s,-1)),('R',s)]
    elif code=='TC-F19':
        log('extrude','Closed perimeter seal, uncompressed purchasing envelope')
        x=p['face_x']-3
        s=ring(x-.8,x,*p['band_y'],*p['band_z'],1.8)
    elif code=='TC-F21':
        log('extrude','Two 0.15 dielectric films, areas only')
        z=p['z_face']
        return [(k,block(*p['label_x'],*v,z-.15,z)) for k,v in
                [('Rating',p['rating_y']),('Credit',p['credit_y'])]]
    else:raise KeyError(code)
    return [('01',one(s))]
