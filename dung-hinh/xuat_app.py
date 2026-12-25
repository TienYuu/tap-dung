"""Xuất dữ liệu cho app: người mẫu (GLB) và chuyển động (tệp .bin nhỏ).
Chạy: python -I dung-hinh/xuat_app.py [mã bài ...]   (không ghi mã nào thì xuất tất cả, kèm người mẫu)
Tệp .bin: u32 độ dài phần đầu, JSON phần đầu, rồi vị trí khớp gốc (f32), góc xoay (i16), dụng cụ (f32)."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import json,struct,importlib,numpy as np
from nguoi import Nguoi; from tu_the import Rig; from glb import Glb; import xuat
DATA=os.path.join(HERE,'..','data')
# mã bài: (mô-đun hoặc mô-đun.hàm, người mẫu)
BAI={'giuong-cung':('giuong_cung','shirt'),'ho-vo-moi':('ho_vo_moi','shirt'),'don-tien':('don_tien','shirt'),'keo-xa':('keo_xa','shorts'),'dip-vong':('dip_vong','shorts')}
BAI.update({k.replace('_','-'):('bat_doan_cam.'+k,'shirt') for k in ('nang_troi','don_cu','ngoai_nhin','lac_dau','vin_chan','nam_dam','nhon_got')})
BAI.update({k.replace('_','-'):('ngu_cam_hi.'+k,'shirt') for k in ('ho_cu','loc_de','loc_ban','gau_van','gau_lac','vuon_nhac','vuon_hai_qua','chim_vuon','chim_bay')})
def ghi(f,rig,T,Q,R,do):
    Q=Q.copy()
    for i in range(1,len(Q)): s=(Q[i]*Q[i-1]).sum(-1)<0; Q[i][s]*=-1
    I=np.round(Q*32767).astype('<i2'); dong=np.ptp(I,axis=0).max(1)>6
    h=dict(fps=round(1/(T[1]-T[0]),4),frames=len(T),bones=[b for b,d in zip(rig.b,dong) if d],still={b:np.round(Q[0,i],5).tolist() for i,b in enumerate(rig.b) if not dong[i]},props=len(do[0]) if do else 0)
    j=json.dumps(h,separators=(',',':')).encode(); j+=b' '*(-(len(j)+4)%4); b=struct.pack('<I',len(j))+j+np.asarray(R,'<f4').tobytes()+I[:,dong].tobytes()
    if do: b+=np.asarray(do,'<f4').tobytes()
    open(f,'wb').write(b); print(os.path.basename(f),len(b)//1024,'KB',len(T),'khung',round(T[-1],2),'giây',int(dong.sum()),'xương')
if __name__=='__main__':
    chon=sys.argv[1:]; assert set(chon)<=set(BAI),'không có bài này'; N={'shirt':Nguoi(.45),'shorts':Nguoi(.7)}; RG={k:Rig(v) for k,v in N.items()}
    if not chon:
        for k,n in N.items(): g=Glb(); xuat.nguoi(g,n,k=='shirt'); f=f'{DATA}/people/{k}.glb'; g.save(f); print(k,os.path.getsize(f)//1024,'KB')
    for k,(m,ng) in BAI.items():
        if chon and k not in chon: continue
        m,_,ham=m.partition('.'); M=importlib.import_module(m)
        if m=='keo_xa': M.can_tay(RG[ng])
        T,Q,R,P,*do=getattr(M,ham or 'build')(RG[ng]); ghi(f'{DATA}/motion/{k}.bin',RG[ng],T,Q,R,do[0] if do else None)
        if m=='dip_vong':
            for t in (.4,4.1): p=P[int(t*12.5)][1]; print(' dip',t,'vai',p['upperarm01.L'].round(3),'khuỷu',p['lowerarm01.L'].round(3),'cổ tay',p['wrist.L'].round(3),'cổ chân',p['foot.L'].round(3),'tay dài',round(float(np.linalg.norm(p['upperarm01.L']-p['wrist.L'])),3))
