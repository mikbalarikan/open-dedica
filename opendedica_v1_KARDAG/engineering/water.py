"""KARDAG D12. Global mm. Inert section and access studies only."""
from math import radians, tan
from itertools import product
from build123d import Axis, Box, Cylinder, Plane, Polygon, Pos, extrude, fillet


def build(code, p, log):
    """Return independent occurrences. Purchased interfaces are trial geometry."""
    def mid(v):
        return (v[0]+v[1])/2

    def span(v):
        return v[1]-v[0]

    def grow(v, g):
        return v[0]-g, v[1]+g

    def about(c, d):
        return c-d/2, c+d/2

    def round_edges(a, edges, r, note):
        log("fillet", f"{note} R{r:g} on {len(edges)} geometrically selected edges")
        return fillet(edges, r)

    def box(x, y, z, r=0, axis=Axis.Y):
        log("extrude", f"Rectangular section X{x} Y{y} Z{z} mm")
        a = Pos(mid(x),mid(y),mid(z))*Box(span(x),span(y),span(z))
        if r:
            a = round_edges(a, a.edges().filter_by(axis), r, "Parallel corners")
        return a

    def rod(x, yz, interval, d, axis="Y"):
        log("extrude", f"Round D{d:g} at X{x:g}, transverse {yz:g}, {axis}{interval}")
        pos = (x,mid(interval),yz) if axis=="Y" else (x,yz,mid(interval))
        rot = (-90,0,0) if axis=="Y" else (0,0,0)
        return Pos(*pos)*Cylinder(d/2,span(interval),rotation=rot)

    def profile(plane, pts, ab):
        log("extrude", f"{plane} local section {pts}, normal interval {ab}")
        pl = Plane.YZ if plane=="YZ" else Plane.XY
        return extrude(pl.offset(ab[0])*Polygon(*pts,align=None), amount=span(ab), dir=pl.z_dir)

    def cut(a,b,note):
        log("cut",note)
        return a-b

    def join(a,b,note):
        log("union",note)
        return a+b

    def lip(x,y,z,r,bottom):
        t=box(x,y,z,r)
        return round_edges(t,[e for e in t.edges() if abs(e.center().Y-y[0])<1e-6],
                           bottom,"Continuous cavity floor")

    def duct(x,z,wall=0,base=(-9,-10),flow=(-310,-298),h=2):
        # Same nominal section across both wall penetrations and the flush duct.
        f=lambda at: base[0]+(at-flow[0])*span(base)/span(flow)
        u,v=z
        return profile("YZ",[(f(u)-wall,u),(f(v)-wall,v),(f(v)+h+wall,v),
                             (f(u)+h+wall,u)],grow(x,wall))

    def occurrences(seq):
        return [(f"{i:02d}",s) for i,s in enumerate(seq,1)]

    tag=code.removeprefix("TC-")
    if tag=="C06":
        x,z=p["x_mm"],p["z_mm"]
        lo,hi=p["pan_y_mm"]
        top=p["y_mm"][1]
        bay=grow(p["pan_x_trial_mm"],.5)
        a=box(x,(p["pad_top_y_trial_mm"],top),z,3)
        a=cut(a,box(bay,(lo,top+1),grow(z,1)),"Dry uprights beside removable pan")
        a=cut(a,box(bay,(p["pad_top_y_trial_mm"]-1,lo-4),grow(z,1)),"Leave 4 mm pan bridge")
        a=join(a,box(bay,(lo,hi+.3),(-310,z[1])),"Front sill with collar land")
        a=join(a,box(bay,(lo,hi+.3),(z[0],-347)),"Rear sill with collar land")
        a=cut(a,box(p["duct_window_x_trial_mm"],p["duct_window_y_trial_mm"],(-311,-306)),
              "Clear window for nonprinted overflow")
        a=cut(a,box(grow(x,-4),(top-1.5,top+1),grow(z,-2),5),"Inset liner bearing")
    elif tag=="F18":
        log("pattern","Four independent rear pad landings")
        return occurrences(rod(x,z,p["y_trial_mm"],p["contact_d_trial_mm"]) for x,z in
                           product(p["centres_x_trial_mm"],p["centres_z_trial_mm"]))
    elif tag=="C21":
        y=p["drawer_y_trial_mm"]
        a=box(p["tray_x_mm"],y,p["tray_z_mm"],p["radius_trial_mm"])
        a=cut(a,lip(p["well_x_mm"],(p["well_floor_y_trial_mm"],y[1]+1),
                    p["well_z_trial_mm"],p["radius_trial_mm"],.85),"Open washable drip well")
        for z in [(-9,-7),(71,73)]:
            a=join(a,box((-64,48),(26,y[1]),z),"Integral grid end bearing")
        a=cut(a,box((-21.5,21.5),(11.5,20.5),(77.2,84),.6,Axis.Z),"Blind dry pull seat")
    elif tag=="C22":
        x,z=p["axis_xz_trial_mm"]
        d,h=p["body_dh_trial_mm"]
        fd,fh=p["flag_dh_trial_mm"]
        f=p["floor_y_trial_mm"]
        a=rod(x,z,(f,f+h),d)
        a=join(a,rod(x,z,(f+h,f+h+fh),fd),"Integral stem, shown down")
        a=round_edges(a,[e for e in a.edges() if abs(e.center().Y-(f+h+fh))<1e-6],1,"Flag crown")
    elif tag=="C23":
        x,y,z=p["grid_x_trial_mm"],p["grid_y_trial_mm"],p["grid_z_trial_mm"]
        a=box(x,y,z,4)
        w,n=p["rib_width_trial_mm"],p["rib_count_trial"]
        pitch=(span(x)-w)/(n-1)
        log("pattern",f"{n} longitudinal ribs, pitch {pitch:g} mm")
        for i in range(n-1):
            left=x[0]+i*pitch+w
            a=cut(a,box((left,left+pitch-w),grow(y,1),grow(z,-4),1.5),"Drain slot")
        cx,cz=p["flag_axis_trial_xz_mm"]
        a=join(a,rod(cx,cz,y,15),"Rejoin cut ribs around flag")
        a=cut(a,rod(cx,cz,grow(y,1),p["flag_clear_d_trial_mm"]),"Round flag opening")
    elif tag=="C24":
        y=(p["grid_land_y_trial_mm"],p["top_y_mm"])
        z=p["outside_z_mm"]
        a=box(p["outside_x_mm"],y,z,4)
        r0,r1=p["return_x_trial_mm"]
        a=cut(a,box((-69.25,r0),grow(y,1),(-9.25,73.25),4.25),"Lift-out rest opening")
        drop=p["return_drop_trial_mm"]
        a=cut(a,profile("XY",[(r0,y[1]-drop),(r1,y[1]),(r1,y[1]+1),(r0,y[1]+1)],(-5,69)),
              "Wet return ramp toward left over well")
    elif tag=="C27":
        b,t=p["face_y_trial_mm"]
        w=p["face_bottom_width_trial_mm"]/2
        u=w-(t-b)/tan(radians(p["side_angle_deg"]))
        a=profile("XY",[(-w,b),(w,b),(u,t),(-u,t)],p["installed_z_trial_mm"])
        a=round_edges(a,a.edges().filter_by(Axis.Z),1,"Taper corners")
    elif tag=="C29":
        x,y,z=p["x_mm"],p["y_mm"],p["z_mm"]
        a=box(x,y,z,7)
        a=cut(a,box(grow(x,-4),grow(y,1),grow(z,-2),5),"Liner slip pocket")
        a=cut(a,box((x[0]-1,x[0]+9),(y[0]+8,y[1]+1),grow(z,1)),"Clear left sightline")
        a=cut(a,box((x[0]+8,x[1]-13),(y[0]+10,y[1]+1),grow(z,1)),
              "Open front and rear, retained right spine")
        a=cut(a,box((x[1]-5,x[1]+1),(y[0]+12,y[1]-12),grow(z,-10),3,Axis.X),
              "Service slot through dry spine")
    elif tag=="C36":
        x,z=p["axis_xz_trial_mm"]
        b,t=p["floor_y_trial_mm"],p["stop_y_trial_mm"]
        a=rod(x,z,(b,t+1),p["od_trial_mm"])
        a=cut(a,rod(x,z,(b-1,t),p["id_trial_mm"]),"Open bottom and annular travel stop")
        a=cut(a,rod(x,z,(t-1,t+2),p["stem_opening_trial_mm"]),"Stem guide")
        for w,d in [(8,24),(24,8)]:
            a=cut(a,box(about(x,w),(b-1,t-2),about(z,d)),"Wash-through lower cage")
    elif tag=="C37":
        x,z=p["axis_x_trial_mm"],p["axis_z_trial_mm"]
        hi=p["lid_y_mm"][1]
        a=box(about(x,112),(hi-4,hi),(z-15,z+3),3)
        a=cut(a,box(about(x,96),(hi-5,hi+1),(z-8,z+6),2),"Stowed bail finger opening")
        for cx in (x-52,x+52):
            a=cut(a,rod(cx,z,(hi-5,hi+1),3),"Pivot datum only, no retention assumed")
    elif tag=="W02":
        x,z=p["clear_x_mm"],p["clear_z_mm"]
        f,r=p["bottom_y_mm"],p["radius_trial_mm"]
        t=1.5
        a=box(grow(x,t),(f-t,230),grow(z,t),r+t)
        a=cut(a,box(x,(f,231),z,r),"Clear liner section, no mould draft assumed")
        for cx in (-55.485,-16.515):
            a=cut(a,rod(cx,mid(z),(f-2,f+1),11),"Trial disconnect pilot only")
    elif tag=="W03":
        w,d,_=p["scan_bounds_local_mm"]
        x,z=mid(p["assumed_x_mm"]),p["assumed_z_mm"]
        lo=p["seat_bottom_y_trial_mm"]
        a=box(about(x,w),(lo,15),about(z,d),4)
        a=cut(a,box((x+w/2-8,x+w/2+1),(lo-1,16),(z+d/2-6,z+d/2+1)),
              "Asymmetric service key study")
        for cx in p["assumed_x_mm"]:
            a=cut(a,rod(cx,z,(lo-1,16),11),"Paired pilot allowance")
    elif tag=="W04":
        x,z=p["x_mm"],p["z_mm"]
        b,t=p["lid_y_mm"]
        a=box(x,(b,t-4),z,7)
        a=join(a,box(x,(t-4,t),(z[1]-12,z[1]),5),"Raised lip beside stowed bail")
        a=cut(a,rod(x[0]+15,mid(z),(b-1,t+1),3),"Vessel vent location study")
    elif tag in ("W05","W06"):
        x=p["port_candidates_x_mm"][0 if tag=="W05" else 1]
        z,f=p["seat_z_trial_mm"],p["liner_floor_y_mm"]
        a=rod(x,z,(p["seat_y_trial_mm"]+5,f),10)
        a=join(a,rod(x,z,(16.5,22.5),18),"Trial shoulder, no valve internals")
        a=cut(a,rod(x,z,(p["seat_y_trial_mm"],f+1),6),"Gauge bore, isolation unverified")
    elif tag=="W07":
        seq=[]
        for x in about(-36,p["scan_pitch_trial_mm"]):
            a=rod(x,-328.5,(15,16.5),16)
            seq.append(cut(a,rod(x,-328.5,(14,17),11),"Nominal seal land, no squeeze model"))
        return occurrences(seq)
    elif tag=="W08":
        x,z=p["centre_xz_trial_mm"]
        top=p["seat_bottom_y_trial_mm"]
        a=box(about(x,140),(p["pan_rim_y_trial_mm"]+.3,top),about(z,37.4),2)
        pts=[(x-67,top-.3),(x,top-1.2),(x+67,top-.3),(x+67,top+1),(x-67,top+1)]
        a=cut(a,profile("XY",pts,about(z,34)),"Bilateral fall to open drain")
        a=cut(a,box(about(x,10),(top-3,top+1),about(z,34),2),"Continuous collar outlet")
        for cx in (x-36,x+36):
            a=join(a,rod(cx,z,(top-1.3,top),8),"Trial seat bearing")
    elif tag=="W09":
        x,y,z=p["trial_x_mm"],p["y_mm"],p["trial_z_mm"]
        wall=p["trial_wall_mm"]
        a=box(x,y,z,4)
        a=cut(a,lip(grow(x,-wall),(y[0]+p["trial_base_mm"],y[1]+1),grow(z,-wall),2,1),
              "Washable local collector")
        inv=p["trial_outlet_invert_y_mm"]
        a=cut(a,duct(p["trial_outlet_x_mm"],(z[1]-wall-1,z[1]+1),base=(inv,inv-1)),
              "Extend 1 in 12 fall back through collector")
    elif tag in ("W11","W16"):
        x=p["hole_x_mm"][1 if tag=="W11" else 0]
        y,z=p["hole_y_mm"],p["panel_outer_z_mm"]
        a=rod(x,y,(z-4,z+30),8,"Z")
        a=cut(a,rod(x,y,(z-5,z+31),5,"Z"),"Axial passage gauge only, not hose OD or routing")
    elif tag=="W17":
        x,z=p["provisional_centre_xz_mm"]
        w,d,h=p["catch_trial_XZY_mm"]
        a=box(about(x,w+4),(-8-h,-6),about(z,d+4),5)
        a=cut(a,box(about(x,w),(-6-h,-5),about(z,d),3),"Loose catch shoe, off machine")
    elif tag=="W18":
        x=p["clear_x_trial_mm"]
        flow=p["flow_z_trial_mm"]
        z=(flow[0],p["dock_plane_z_trial_mm"])
        inv,h=p["invert_y_trial_mm"],p["clear_height_trial_mm"]
        a=duct(x,z,p["wall_trial_mm"],inv,flow,h)
        a=cut(a,duct(x,grow(z,1),0,inv,flow,h),"Option A flush closed duct, seal plane at drawer face")
    elif tag=="W19":
        x,y,z=p["drawer_x_mm"],p["drawer_y_mm"],p["drawer_z_mm"]
        r,t=p["internal_plan_radius_mm"],p["wall_mm"]
        a=box(x,y,z,r+t)
        a=cut(a,lip(grow(x,-t),(y[0]+p["floor_mm"],y[1]+1),grow(z,-t),r,p["internal_floor_fillet_mm"]),
              "Level undivided receiver, both drain landings integral")
        a=cut(a,duct((-60,-12),(z[0]-1,z[0]+t+1)),"Option A inlet passage requiring sealed butt joint")
        px,py,pz=p["trial_pull_x_mm"],p["trial_pull_y_mm"],p["trial_pull_z_mm"]
        a=join(a,box(px,py,pz,4,Axis.Z),"Integral pull ahead of front liquid wall")
        a=cut(a,box(grow(px,-4),grow(py,-3),(pz[0]+2,pz[1]+1),3,Axis.Z),"External finger recess")
    elif tag=="W25":
        cy,cz=p["carrier_origin_yz_mm"]
        ly,lz=p["ridge_local_yz_mm"]
        x=grow(p["foot_screw_x_mm"],-5)
        z=about(cz+ly,26)
        b=round(cy-lz+13,6)
        a=box(x,(b,b+14),z,3)
        a=cut(a,lip(grow(x,-1.5),(b+1.5,b+15),grow(z,-1.5),1.5,1),
              "Local lift-out intercept only, no carrier cuts")
    elif tag=="W26":
        x=p["drain_x_mm"]
        f,r=p["drain_z_mm"]
        a=box((x-14,x+12),(0,2),(f-16,f+14),3)
        for xx,zz in [((x+8,-53),(f-8,f+6)),((-65,-53),(r+15,f)),
                      ((x+8,-53),(r+12,r+22)),((x-14,x+12),(r-14,r+23)),
                      ((x-10,x+8),(-249,r-6))]:
            a=join(a,box(xx,(0,2),zz),"Bypass hard seats on wet side")
        a=join(a,box((x-10,p["wet_x_limit_mm"]-2),(0,6),(-249,-246)),"Partial rear upstand")
        for z in (f,r):
            a=cut(a,rod(x,z,(-1,3),p["drain_d_mm"]),"Keep original base drain open")
        sx,sy,sz=p["splash_x_mm"],p["splash_y_mm"],p["splash_z_mm"]
        screen=box(sx,sy,sz)
        for side in [(sx[0],sx[0]+2),(sx[1]-2,sx[1])]:
            screen=join(screen,box(side,sy,(p["return_end_z_mm"],sz[0])),
                        "Folded 2 mm return toward rear, no new plate holes")
        screen=round_edges(screen,screen.edges().filter_by(Axis.Y),.75,"Screen bends and return ends")
        screen=round_edges(screen,[e for e in screen.edges() if any(abs(e.center().Y-y)<1e-6 for y in sy)],
                           .4,"Washable top and bottom perimeters")
        return occurrences([a,screen])
    elif tag=="W27":
        y,z=p["centre_y_mm"],p["panel_z_mm"]
        seq=[]
        for x in p["centres_x_mm"]:
            a=rod(x,y,z,p["bore_d_mm"]-.3,"Z")
            a=join(a,rod(x,y,(z[0]-1,z[0]),14.4,"Z"),"Rear insulating flange")
            seq.append(cut(a,rod(x,y,(z[0]-2,z[1]+1),8.6,"Z"),"Passage, no strain relief assumed"))
        return occurrences(seq)
    else:
        raise KeyError(code)
    return occurrences([a])
