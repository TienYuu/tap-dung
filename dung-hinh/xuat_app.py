"""Xuất chuyển động cho app (tệp .bin nhỏ).
Chạy: python -I dung-hinh/xuat_app.py [mã bài ...]   (không ghi mã nào thì xuất tất cả). Người mẫu dựng ở kho nguoi-mau-3d.
Tệp .bin: u32 độ dài phần đầu, JSON phần đầu, rồi vị trí khớp gốc (f32), góc xoay (i16), dụng cụ (f32)."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(os.environ.get('NGUOI_MAU',os.path.join(HERE,'..','..','nguoi-mau-3d')),'dung-hinh')]   # tu_the.py, khung.json ở kho nguoi-mau-3d
import json,struct,importlib,numpy as np
from tu_the import Khung,Rig; import noi_tiep,can_bang,khuyu_vai
DATA=os.path.join(HERE,'..','data')
# các bài liền: mỗi mô-đun có ca_bai(rig) dựng lần lượt các thức nối liền nhau
CA_BAI=['bat_doan_cam','ngu_cam_hi','thai_cuc','bat_cuc','dich_can_kinh']
# bài tập lẻ: mã bài -> mô-đun hoặc mô-đun.hàm
BAI={'keo-xa':'keo_xa','dip-vong':'dip_vong'}
BAI.update({k.replace('_','-'):f'{m}.{k}' for m,ds in {
 'tap_xa':'treo_nguoi keo_ba_vai hit_ngua ha_cham keo_rong keo_chu_l keo_cung_thu co_goi_treo co_goi_xoay nang_chan_treo cham_xa front_lever_goi keo_nam dip_xa_don chong_xa_kep dip_xa_kep co_goi_xa_kep chu_l_xa_kep treo_chu_l hit_xa_kep nang_chan_xa_kep keo_xa_kep',
 'tap_vong':'chong_vong keo_vong cheo_vong keo_mat_vong cuon_vong chu_y_vong chong_day_vong ep_nguc_vong lan_vong duoi_tay_vong squat_vong',
 'tap_ta':'cuon_ta cuon_bua day_vai nang_ngang cheo_ta cheo_mot_tay vai_sau_ta nhun_vai_ta goblet rdl_ta rdl_mot_chan lunge_ta bulgarian_ta ep_ta_san duoi_tay_nam keo_qua_dau tay_sau_dau cheo_plank xach_ta xoay_nga thruster vung_ta cuon_co_tay nghieng_suon nang_truoc_ta',
 'tap_tay_khong':'chong_day chong_day_goi chong_day_doc chong_day_chan_cao chong_day_kim_cuong chong_day_rong chong_day_lech chong_day_pike dip_ghe plank plank_nghieng nam_rong bo_lat gap_bung nang_chan_nam dap_xe leo_nui sieu_nhan chim_cho gap_chu_v squat lunge squat_ben cau_mong cau_mong_mot_chan buoc_len_ghe nhon_got_dung ngoi_tua_tuong squat_mot_chan nhay_squat burpee sau_do tu_the_qua trong_chuoi chong_day_gia_planche chong_day_lan plank_cham_vai plank_ngua nang_dui_trong squat_sumo lunge_cheo lunge_nhay gap_hong ha_dui_sau cau_mong_buoc nhon_got_mot_chan',
 'animal_flow':'af_co_tay af_gau_tinh af_cua_tinh af_gau_nap af_song_lung af_vuon_mo af_cua_vuon af_bo_cap af_gau_vuon af_gau_di af_cua_di af_vuon_ngang af_ech af_xoay_duoi af_da_ngang af_buoc_truoc af_gau_lon af_bao af_gau_ngang af_vuon_tien af_cham_xoay af_buoc_xuyen af_da_truoc',
 'khoi_dong':'kd_nang_goi kd_nhay_dang kd_vong_tay kd_dang_tay kd_ba_vai kd_meo_bo kd_xoay_nguc kd_xoay_hong kd_vung_chan kd_lunge_xoay kd_co_chan',
 'gian_co':'gc_co gc_nguc_cua gc_vai_cheo gc_tay_sau gc_cang_tay gc_em_be gc_ran_ho_mang gc_dui_truoc gc_gap_hong gc_dui_sau gc_mong gc_buom gc_bap_chan gc_xoay_lung',
 'ky_nang':'front_lever front_lever_mot_chan back_lever back_lever_goi planche planche_goi planche_mo_chan co_nguoi trong_chuoi_tu_do muscle_up_xa muscle_up_vong co_nguoi_goi',
 'them_xa_vong':'treo_gap_tay keo_qua_lai gat_nuoc lon_nguoi danh_lang chu_l_vong cheo_vong_lech day_xoay',
 'animal_flow_2':'af_ca_sau af_xoay_nhay af_da_ngang_nhay af_xoay_vuon af_bo_cap_lat af_vuon_cao',
 'them_san':'chong_day_vo_tay chong_day_mot_tay chong_day_xoay chong_day_pike_ghe chong_day_trong_chuoi len_xuong_khuyu dragon_flag gap_nguoc quy_nga day_hong_ghe cau_lung nhay_ngang',
 'tap_bu':'copenhagen_goi copenhagen nhon_got_ngoi nhay_nhon nhac_mui_chan dung_mot_chan nang_chan_sap nang_nguc_sap squat_tom',
}.items() for k in ds.split()})
DUNG={'kd-nang-goi','nhon-got-dung','nhon-got-mot-chan','lunge-cheo','lunge','lunge-ta','dung-mot-chan','squat-tom'}   # bài lẻ cần giữ thăng bằng: chỉ hai chân tì sàn
def ghi(f,rig,T,Q,R,do):
    Q=Q.copy()
    for i in range(1,len(Q)): s=(Q[i]*Q[i-1]).sum(-1)<0; Q[i][s]*=-1
    I=np.round(Q*32767).astype('<i2'); dong=np.ptp(I.astype(int),axis=0).max(1)>6
    h=dict(fps=round(1/(T[1]-T[0]),4),frames=len(T),bones=[b for b,d in zip(rig.b,dong) if d],still={b:np.round(Q[0,i],5).tolist() for i,b in enumerate(rig.b) if not dong[i]},props=len(do[0]) if do else 0)
    j=json.dumps(h,separators=(',',':')).encode(); j+=b' '*(-(len(j)+4)%4); b=struct.pack('<I',len(j))+j+np.asarray(R,'<f4').tobytes()+I[:,dong].tobytes()
    if do: b+=np.asarray(do,'<f4').tobytes()
    open(f,'wb').write(b); print(os.path.basename(f),len(b)//1024,'KB',len(T),'khung',round(T[-1],2),'giây',int(dong.sum()),'xương')
def bo(m,rig,chon):
    """Dựng cả bài m, ghi các thức được chọn, báo góc lệch chỗ nối."""
    truoc=None; cac=[]
    for ten,(T,Q,R,P,*do) in importlib.import_module(m).ca_bai(rig):
        if truoc:
            g,i=noi_tiep.lech(Q[0],truoc[0]); Q,R=noi_tiep.khop_dau(Q,R,*truoc); print(f'   nối vào {ten}: lệch {g:.1f} độ ở {rig.b[i]}')
        truoc=Q[-1],R[-1]; cac.append((ten,T,Q,R,do[0] if do else None))
    # xếp cả bài thành một chuỗi liền trên sàn rồi giữ thăng bằng, để chỗ nối vẫn khớp
    cho,cat,q,r=np.zeros(3),[],[],[]
    for ten,T,Q,R,do in cac:
        noi=bool(r); cho=(r[-1][-1]-R[0])*[1,0,1] if noi else cho   # khung đầu là khung cuối thức trước, chỉ tính một lần
        cat.append((sum(map(len,q))-noi,len(Q),cho)); q.append(Q[noi:]); r.append((R+cho)[noi:])
    q,r=np.concatenate(q),np.concatenate(r); nhip=1/(cac[0][1][1]-cac[0][1][0]); q,r,_=can_bang.giu(rig,q,r,nhip,neo=(0,len(q)-1),bao=m)
    q,r=noi_tiep.khop_dau(q,r,q[-1],r[-1])   # chạy lại từ đầu cũng liền
    q=khuyu_vai.sua(rig,q,r,bao=m,neo=(0,len(q)-1))
    for (ten,T,Q,R,do),(a,n,cho) in zip(cac,cat):
        k=ten.replace('_','-')
        if not chon or k in chon: ghi(f'{DATA}/motion/{k}.bin',rig,T,q[a:a+n],r[a:a+n]-cho,do)
if __name__=='__main__':
    chon=sys.argv[1:]; rig=Rig(Khung())
    bai={m:{f.replace('_','-') for f in importlib.import_module(m).THU_TU} for m in CA_BAI}; assert set(chon)<=set(BAI).union(*bai.values()),'không có bài này'; het=len(sys.argv)<2
    for m in CA_BAI:
        if het or bai[m]&set(chon): bo(m,rig,chon)
    for k,m in BAI.items():
        if not het and k not in chon: continue
        m,_,ham=m.partition('.'); M=importlib.import_module(m)
        if m=='keo_xa': M.can_tay(rig)
        T,Q,R,P,*do=getattr(M,ham or 'build')(rig)
        if k in DUNG:
            R0=R; Q,R,_=can_bang.giu(rig,Q,R,1/(T[1]-T[0]),bao=k)
            if do and do[0]: do=[[[[*(np.array(o[:3])+R[i]-R0[i]),*o[3:]] for o in d] for i,d in enumerate(do[0])]]   # tạ đi theo tay
        ghi(f'{DATA}/motion/{k}.bin',rig,T,Q,R,do[0] if do else None)
