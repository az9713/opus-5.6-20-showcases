"""Sports shoe of no brand + trouser leg, and the phone with an invented app. `python a_shoe.py` makes the shapes and the screen picture.
Shoe axes: +X toe, +Z up, origin = middle of the sole on the ground. 1 unit = 1 mm."""
import numpy as np, os
HERE=os.path.dirname(os.path.abspath(__file__))
try: import bpy; from kit import *
except ImportError: from sdf import *
def gen():
    out={}; lo=np.float32((-150,-60,-3)); h=1.3; p=grid(lo,(150,60,125),h); x,y,z=p[...,0],p[...,1],p[...,2]
    W=np.interp(x,[-143,-138,-125,-100,-50,0,50,95,122,136,143],[0,16,27,33,31,34,44,46,37,20,0]); y0=np.interp(x,[-140,-40,60,140],[0,3,0,-7]); a=np.abs(y-y0); top=np.interp(x,[-140,-60,40,140],[36,30,22,30]); d2=np.maximum((a-W)*.8,np.abs(x)-137)
    so=np.maximum(d2+np.abs(z-14)*.05,np.maximum(z-top,-z-0*x)); so=np.maximum(so,np.maximum(d2,-z+np.maximum(x-95,0)**2*.006))                      # toe spring
    g=np.abs(((x+np.abs(y-y0)*.75)%15)-7.5)-2.0; ch=np.abs(((y-y0)%22)-11)-1.6; gr=np.minimum(g,ch); so=np.maximum(so,-np.maximum(gr,z-4.6-np.maximum(x-95,0)**2*.006)); so=np.maximum(so,-np.maximum(np.abs(z-top+3.)-1.0,-(d2+1.2)))        # tread, groove
    H=np.interp(x,[-141,-125,-90,-50,-10,30,70,105,130,143],[60,96,108,108,98,80,64,55,44,20]); w=np.maximum(W*.97,1); q=((a/w)**2.5+(np.maximum(z,0)/H)**2.5)**(1/2.5); up=(q-1)*np.minimum(w,H)*.75; up=np.maximum(np.maximum(up,14-z),np.abs(x)-135); up=np.maximum(up,-ell(p,(-78,2,112),(48,25,42)))
    for i in range(7): xx=-28+i*13; hh=np.interp(xx,[-50,-10,30,70],[108,98,80,64]); up=su(up,chain(p,[(xx-5,-24,hh*.80),(xx,-9,hh*.985),(xx+3,9,hh*.985),(xx-3,24,hh*.80)],[2.4]*4),1.5)
    up=up+.5*noise(p,.04,2,2); d=np.minimum(so,up); v,f,_=mc(d,lo,h); v=smooth_mesh(v,f,1); X,Y,Z=v.T; tp=np.interp(X,[-140,-60,40,140],[36,30,22,30]); ay=np.abs(Y); hx=np.interp(X,[-50,-10,30,70],[108,98,80,64])
    c=np.where((Z<7)[:,None],np.float32((.30,.13,.05)),np.where((Z<tp+.4)[:,None],np.float32((.80,.78,.72)),np.float32((.045,.13,.19)))); pan=(Z>tp+.4)&((X>92+.35*(Z-40))|(X<-98+.3*(Z-60))|(np.abs(X+18+.75*(Z-55))<8)); c=np.where(pan[:,None],np.float32((.85,.45,.10)),c); lace=(np.abs(((X+28+6.5)%13)-6.5)<3.6)&(X>-34)&(X<58)&(Z>hx*.78)&(ay<26); c=np.where(lace[:,None],np.float32((.85,.83,.78)),c); c=c*(1+.12*noise(v,.05,4,3))[:,None]
    c=np.where((Z<30)[:,None],c*(.55+.45*st(2,26,Z))[:,None],c); out.update(shoe_v=v,shoe_f=f,shoe_c=c.astype(np.float32)); print('shoe',len(v))
    lo=np.float32((-38,-6,-78)); h=.6; p=grid(lo,(38,6,78),h); d=np.maximum(rbox(p,(0,0,0),(36,30,75),9.)*1.,rbox(p,(0,0,0),(36,4.2,75),1.6)); d=su(d,rbox(p,(-18,4.6,56),(12,1.2,12),1.2),.6); v,f,_=mc(d,lo,h); out.update(ph_v=v,ph_f=f); np.savez_compressed(HERE+'/cache/shoe.npz',**out)
    screen()
def screen():
    """invented app: post with a photo from our own film (cache/photo.png, or a gradient)"""
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    W_,H_=1080,2250; I=Image.new('RGB',(W_,H_),(250,248,243)); D=ImageDraw.Draw(I); F=lambda s,b='seguisb': ImageFont.truetype(f'C:/Windows/Fonts/{b}.ttf',s); ink=(28,26,24); mut=(130,124,116)
    D.text((60,38),'9:41'.replace('9:41','16:07'),font=F(44),fill=ink); D.rounded_rectangle((940,50,1010,84),9,outline=ink,width=4); D.rectangle((948,58,990,76),fill=ink); D.rounded_rectangle((430,34,650,88),27,fill=(12,12,12))
    D.text((60,130),'pebble',font=F(92,'segoeuib'),fill=(196,58,34)); 
    for k in range(3): D.ellipse((880+k*44,186,900+k*44,206),fill=ink)
    D.ellipse((60,290,170,400),fill=(86,128,62)); D.polygon([(115,308),(142,352),(115,384),(88,352)],fill=(238,232,214)); D.text((200,290),'tiny.walks',font=F(50),fill=ink); D.text((200,348),'on the pavement, 4 min',font=F(38,'segoeui'),fill=mut)
    ph=HERE+'/cache/photo.png'; P=Image.open(ph).convert('RGB') if os.path.exists(ph) else Image.linear_gradient('L').convert('RGB').resize((1280,720)); w,h=P.size; s=min(w,h); P=P.crop(((w-s)//2,(h-s)//2,(w+s)//2,(h+s)//2)).resize((1080,1080),Image.LANCZOS); I.paste(P,(0,440))
    D.text((60,1560),'life from',font=F(150,'segoeuib'),fill=ink); D.text((60,1712),'the eyes of',font=F(150,'segoeuib'),fill=ink); D.text((60,1864),'an ant',font=F(150,'segoeuib'),fill=ink)
    x,y=(880,1985); D.polygon([(x-62,y-20),(x,y+62),(x+62,y-20)],fill=(208,40,40)); D.ellipse((x-65,y-62,x+3,y+6),fill=(208,40,40)); D.ellipse((x-3,y-62,x+65,y+6),fill=(208,40,40)); D.text((60,2070),'2,318 likes   146 replies',font=F(48),fill=mut); D.rounded_rectangle((390,2205,690,2217),6,fill=ink)
    m=Image.new('L',(W_,H_),0); ImageDraw.Draw(m).rounded_rectangle((0,0,W_-1,H_-1),110,fill=255); B=Image.new('RGB',(W_,H_),(4,4,5)); B.paste(I,(0,0),m); B.save(HERE+'/cache/screen.png')
if __name__=='__main__': gen()
def shoe(c=None):
    """returns an empty (shoe origin); children: shoe, trouser leg"""
    e=put(bpy.data.objects.new('shoeroot',None),c); z=npz('shoe')
    def b(nt,N):
        a=N('Attribute',attribute_name='col').outputs[0]; o=N('TexCoord').outputs['Object']; w=N('TexWave',i_Vector=o,i_Scale=.9,i_Distortion=0.); w2=N('TexWave',i_Vector=o,i_Scale=.9,bands_direction='Z'); n=N('TexNoise',i_Vector=o,i_Scale=.25,i_Detail=6.); h=M_(N,'ADD',M_(N,'MULTIPLY',M_(N,'MULTIPLY',w.outputs[1],w2.outputs[1]),.6),n.outputs[0]); return N('BsdfPrincipled',i_Base_Color=mixc(nt,N,1.,a,ramp(N,n.outputs[0],(.3,(.6,.57,.52)),(.6,(1,1,1))),'MULTIPLY'),i_Roughness=.75,i_Normal=N('Bump',i_Strength=.35,i_Distance=.8,i_Height=h).outputs[0])
    mesh('shoe',z['shoe_v'],z['shoe_f'],c,mat('shoe',b,(.1,.25,.35)),col=z['shoe_c'],parent=e)
    P=np.stack([-78-np.linspace(0,60,60),2+0*np.linspace(0,1,60),np.linspace(78,900,60)],1); v,f,uv=tubemesh(P,np.linspace(50,82,60),64); a=np.arctan2(v[:,1],v[:,0]+90); r=1+.06*np.sin(3*a+v[:,2]*.05)+.05*np.sin(v[:,2]*.11+2*np.sin(a))*np.exp(-(v[:,2]-78)/160); cx=np.repeat(P,64,0); v=cx+(v-cx)*r[:,None]
    def d(nt,N): o=N('TexCoord').outputs['Object']; w=N('TexWave',i_Vector=o,i_Scale=.8,bands_direction='DIAGONAL'); n=N('TexNoise',i_Vector=o,i_Scale=.05,i_Detail=6.); return N('BsdfPrincipled',i_Base_Color=mixc(nt,N,w.outputs[1],ramp(N,n.outputs[0],(.3,(.020,.028,.050)),(.7,(.055,.075,.12))),(.09,.11,.15)),i_Roughness=.9)
    mesh('leg',v,f,c,mat('denim',d,(.08,.1,.17)),parent=e); return e
def phone(bright=2.2):
    e=put(bpy.data.objects.new('phoneroot',None)); z=npz('shoe'); mesh('phone',z['ph_v'],z['ph_f'],None,mat('phonebody',lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.05,.055,.065,1),i_Metallic=.8,i_Roughness=.28),(.1,.1,.12)),parent=e)
    def s(nt,N):
        im=bpy.data.images.load(C+'/screen.png',check_existing=True); t=N('TexImage'); t.image=im; nt.links.new(N('UVMap').outputs[0],t.inputs[0]); em=N('Emission',i_Color=t.outputs[0],i_Strength=bright); g=N('BsdfGlossy',i_Roughness=.05); fr=N('Fresnel',i_IOR=1.45); return N('MixShader',i_0=fr.outputs[0],i_1=em.outputs[0],i_2=g.outputs[0])
    m=mat('screen',s,(.95,.93,.9)); m.cycles.emission_sampling='FRONT'; w,h=33.8,70.4; mesh('screen',[(-w,-4.35,-h),(w,-4.35,-h),(w,-4.35,h),(-w,-4.35,h)],[(0,1,2,3)],None,m,uv=[(0,0),(1,0),(1,1),(0,1)],parent=e); return e
def demo(): shoe(); return 0,0,60,560,.12
