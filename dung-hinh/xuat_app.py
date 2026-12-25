"""Xuất dữ liệu cho app: người mẫu (GLB) và chuyển động (tệp .bin nhỏ).
Chạy: python -I dung-hinh/xuat_app.py [mã bài ...]   (không ghi mã nào thì xuất tất cả, kèm người mẫu)
Tệp .bin: u32 độ dài phần đầu, JSON phần đầu, rồi vị trí khớp gốc (f32), góc xoay (i16), dụng cụ (f32)."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import json,struct,importlib,numpy as np
from nguoi import Nguoi; from tu_the import Rig; from glb import Glb; import xuat
DATA=os.path.join(HERE,'..','data')
# mã bài: (mô-đun hoặc mô-đun.hàm, người mẫu)
BAI={'giuong-cung':('giuong_cung','shirt'),'ho-vo-moi':('ho_vo_moi','shirt'),'don-tien':('don_tien','shirt'),'keo-xa':('keo_xa','shorts'),'dip-vong':('dip_vong','shorts')}
BAI.update({k.replace('_','-'):('thai_cuc.'+k,'shirt') for k in 'khoi_the ngua_bom hac_trang lau_goi ty_ba cuon_tay lam_tuoc_trai lam_tuoc_phai van_tay don_tien_hai tham_ma dap_phai quan_nhi dap_trai ha_the_trai ha_the_phai thoi_toa kim_day_bien thiem_thong ban_lan nhu_phong thap_tu thu_the'.split()})
BAI.update({k.replace('_','-'):('bat_doan_cam.'+k,'shirt') for k in ('nang_troi','don_cu','ngoai_nhin','lac_dau','vin_chan','nam_dam','nhon_got')})
BAI.update({k.replace('_','-'):('ngu_cam_hi.'+k,'shirt') for k in ('ho_cu','loc_de','loc_ban','gau_van','gau_lac','vuon_nhac','vuon_hai_qua','chim_vuon','chim_bay')})
BAI.update({k.replace('_','-'):(f'{m}.{k}','shorts') for m,ds in {
 'tap_xa':'treo_nguoi keo_ba_vai hit_ngua ha_cham keo_rong keo_chu_l keo_cung_thu co_goi_treo co_goi_xoay nang_chan_treo cham_xa front_lever_goi keo_nam dip_xa_don chong_xa_kep dip_xa_kep co_goi_xa_kep chu_l_xa_kep',
 'tap_vong':'chong_vong keo_vong cheo_vong keo_mat_vong cuon_vong chu_y_vong chong_day_vong ep_nguc_vong lan_vong duoi_tay_vong squat_vong',
 'tap_ta':'cuon_ta cuon_bua day_vai nang_ngang cheo_ta cheo_mot_tay vai_sau_ta nhun_vai_ta goblet rdl_ta rdl_mot_chan lunge_ta bulgarian_ta ep_ta_san duoi_tay_nam keo_qua_dau tay_sau_dau cheo_plank xach_ta xoay_nga thruster vung_ta cuon_co_tay nghieng_suon',
 'tap_tay_khong':'chong_day chong_day_goi chong_day_doc chong_day_chan_cao chong_day_kim_cuong chong_day_rong chong_day_lech chong_day_pike dip_ghe plank plank_nghieng nam_rong bo_lat gap_bung nang_chan_nam dap_xe leo_nui sieu_nhan chim_cho gap_chu_v squat lunge squat_ben cau_mong cau_mong_mot_chan buoc_len_ghe nhon_got_dung ngoi_tua_tuong squat_mot_chan nhay_squat burpee sau_do tu_the_qua trong_chuoi',
}.items() for k in ds.split()})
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
