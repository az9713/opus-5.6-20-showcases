"""Walk test: blender -b --factory-startup -P test_gait.py. Each frame: at least 3 feet on the ground, and feet on the ground do not move."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *; import a_ant,a_stones as st; reset(); h=st.field(3,(.5,.35,1.6),(9,4.5,60)); S=a_ant.surf_z(h)
for sp,stride in((8.,4.6),(10.5,5.),(26.,11.)):
    t=np.arange(0,6,1/30); P=np.c_[2*np.sin(t),sp*t,0*t]; a=a_ant.Ant('t%g'%sp,P,S,0,stride=stride,hq=0); G=a.G; n=G.sum(1); m=np.linalg.norm(np.diff(a.F,axis=0),axis=2)[G[1:]&G[:-1]]; z=np.abs(a.F[...,2]-h(a.F[...,0],a.F[...,1]))[G]; print('LOG gait speed %g mm/s: feet on the ground min %d mean %.2f; movement of a standing foot max %.6f mm; height error max %.6f mm; frames %d'%(sp,n.min(),n.mean(),m.max(),z.max(),len(t)))
