"""Dựng nhanh một bài ra GLB để xem thử: python thu.py ho_vo_moi ao /tmp/w/js/thu.glb"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import importlib
from nguoi import Nguoi; from tu_the import Rig; from glb import Glb; import xuat
b,ao,out=sys.argv[1:4]; ao=ao=='ao'; n=Nguoi(.45 if ao else .7); rig=Rig(n); g=Glb(); xuat.nguoi(g,n,ao); m=importlib.import_module(b); T,Q,R,P,*_=m.build(rig); g.anim(b,T,Q,R); g.save(out); print(len(T),T[-1]); print({k:v.round(3).tolist() for k,v in rig.h.items() if k in('root','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','foot.L','neck01','head')})
