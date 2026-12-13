"""Original 48 x 23 rear inlet packaging study. Dimensions in mm.
Local X across, Y down and Z out of panel. Single-piece fit gauge.
No vendor surface data. Internal contacts are illustrative only.
"""
from build123d import *

def inlet_study():
    def profile(points,base,height,radius):
        sketch=Polygon(*points,align=None)
        return Pos(0,0,base)*extrude(fillet(sketch.vertices(),radius),amount=height,dir=(0,0,1))
    def tab(x,y,z,a,b,h,r=.18):
        return Pos(x,y,z)*extrude(RectangleRounded(a,b,r),amount=h)
    # Machined silhouette with two mounting ears and a raised socket rim
    shell=profile([(-24,-4),(-15,-11.5),(15,-11.5),(24,-4),(24,4),(15,11.5),(-15,11.5),(-24,4)],0,2.6,1.8)
    shell=fillet(shell.faces().sort_by(Axis.Z)[-1].edges(),.38)
    shell+=tab(0,0,-16,27.5,19.5,16.25,1.9)
    rim=tab(0,0,2.45,29.5,21.3,2.55,2.5)
    shell+=fillet(rim.faces().sort_by(Axis.Z)[-1].edges(),.5)
    def well(dx):
        return [(-12-dx,-3),(-7-dx,-8-dx),(7+dx,-8-dx),(12+dx,-3),(12+dx,8+dx),(-12-dx,8+dx)]
    shell-=profile(well(0),-11.5,19,.85)
    shell-=profile(well(.52),4.3,1.2,1.1)
    for x in [-20,20]:
        shell-=Pos(x,0,-1)*Cylinder(1.75,6,align=(Align.CENTER,Align.CENTER,Align.MIN))
        shell-=Pos(x,0,.59713641)*Cone(1.75,2.9,1.15,align=(Align.CENTER,Align.CENTER,Align.MIN))
        shell-=Pos(x,0,1.74713641)*Cylinder(3.25,3,align=(Align.CENTER,Align.CENTER,Align.MIN))
    for x,y in [(-7,3),(7,3),(0,-3.5)]:
        blade=tab(x,y,-12,1.65,3.9,13+(1.4 if not x else 0))
        shell+=chamfer(blade.faces().sort_by(Axis.Z)[-1].edges(),.12)
        shell+=tab(x,y,-23.5,4.5,.8,8)
    assert len(shell.solids())==1 and shell.is_valid
    return (Pos(50,235,43)*Rot(-90,0,0)*shell).solids()[0]
