"""Original supplementary S-series construction and analytical oracles.
G-series definitions are supplied by the independent auditor; S-series unchanged.
All coordinates in mm, volume in mm³. No native library required to read specs.
"""
from math import pi

FIXTURES={
 'OF-S01':{'name':'Rectangular cuboid','dimensions':(60,40,30),'volume':72000,'construction':'Box (0,0,0), size 60×40×30'},
 'OF-S02':{'name':'Stepped block','dimensions':(70,40,35),'volume':62000,'construction':'Box (0,0,0), 70×40×15; fuse box (0,0,15), 25×40×20'},
 'OF-S03':{'name':'Asymmetric L-shaped solid','dimensions':(70,50,20),'volume':43000,'construction':'Fuse boxes (0,0,0), 70×20×20 and (0,0,0), 25×50×20'},
 'OF-S04':{'name':'Through-hole block','dimensions':(60,40,30),'volume':72000-2560*pi,'construction':'Box 60×40×30 minus cylinder radius 8 along +Y from (22,-1,12), length 42'},
 'OF-S05':{'name':'Blind-hole block','dimensions':(60,40,30),'volume':72000-882*pi,'construction':'Box 60×40×30 minus cylinder radius 7 along +Z from (20,15,12), length 19'},
 'OF-S06':{'name':'Cylinder','dimensions':(40,40,50),'volume':20000*pi,'construction':'Cylinder radius 20 from (20,20,0), +Z, height 50'},
 'OF-S07':{'name':'Inclined-face solid','dimensions':(60,40,45),'volume':54000,'construction':'XZ triangle (0,0),(60,0),(60,45) at Y=0, extruded +Y by 40'},
 'OF-S08':{'name':'Multi-feature engineering solid','dimensions':(90,60,40),'volume':90*60*20+30*60*20-25*pi*40-15*12*8,'construction':'Base 90×60×20; fuse step (0,0,20) 30×60×20; radius-5 vertical through-hole at (15,30,-1), length 42; subtract blind rectangular recess (55,12,12), size 15×12×9'},
 'OF-S09':{'name':'Asymmetric blind pocket','dimensions':(48,32,28),'volume':41688,'construction':'Box 48×32×28 minus pocket (9,-1,6), size 12×12×10; front opening, depth 11'},
}

AUDITOR_FIXTURES={
 'OF-G01':{'name':'Auditor cuboid','dimensions':(100,60,40),'volume':100*60*40,'construction':'Box 100×60×40 at origin'},
 'OF-G02':{'name':'Auditor stepped block','dimensions':(100,60,40),'volume':100*60*20+40*60*20,'construction':'Box 100×60×20; fuse 40×60×20 at (0,0,20)'},
 'OF-G03':{'name':'Auditor L-shaped solid','dimensions':(100,60,30),'volume':(100*60-60*40)*30,'construction':'Box 100×60×30; remove x=40..100, y=20..60 through full height'},
 'OF-G04':{'name':'Auditor through-hole block','dimensions':(100,60,40),'volume':100*60*40-100*pi*40,'construction':'Box 100×60×40; vertical through-hole radius 10 centred (50,30)'},
 'OF-G05':{'name':'Auditor blind-hole block','dimensions':(100,60,40),'volume':100*60*40-100*pi*12,'construction':'Box 100×60×40; vertical radius-10 blind hole centred (50,30), z=28..40'},
 'OF-G06':{'name':'Auditor cylinder','dimensions':(50,50,70),'volume':625*pi*70,'construction':'Cylinder radius 25 centred (25,25), vertical height 70'},
 'OF-G07':{'name':'Auditor inclined solid','dimensions':(100,60,60),'volume':100*(20+60)/2*60,'construction':'XZ quadrilateral (0,0),(100,0),(100,60),(0,20), extruded +Y 60'},
 'OF-G08':{'name':'Auditor multi-feature solid','dimensions':(100,60,40),'volume':100*60*20+40*60*20-64*pi*40-20*15*8,'construction':'G02 step; vertical radius-8 through-hole (20,30); recess x=60..80,y=10..25,z=12..20'},
}
ALL_FIXTURES={**FIXTURES,**AUDITOR_FIXTURES}
