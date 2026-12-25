"""Đọc mô hình giải phẫu Écorché (Charleeh/ecorche, CC BY-SA 4.0): từng cơ, từng xương là một lưới có tên."""
import json,os,struct,numpy as np
NGUON=os.environ.get('ECORCHE','/home/user/charleeh/ecorche')+'/model/ecorche.glb'
KIEU={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; SO={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}; CHIA={5120:127,5121:255,5122:32767,5123:65535}
def doc():
    """Danh sách bộ phận: name, layer, side, P (mét, y lên, z ra trước), N, C (màu đỉnh 0..1), I (tam giác)."""
    b=open(NGUON,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype(KIEU[a['componentType']]); k=SO[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride',t.itemsize*k)
        x=np.lib.stride_tricks.as_strided(np.frombuffer(B,t,offset=o,count=((a['count']-1)*s)//t.itemsize+k),(a['count'],k),(s,t.itemsize)).astype(float); return x/CHIA[a['componentType']] if a.get('normalized') else x
    out=[]
    def di(i,M):
        q=j['nodes'][i]; L=np.eye(4)
        if 'matrix' in q: L=np.array(q['matrix']).reshape(4,4).T
        else:
            L[:3,:3]=np.diag(q.get('scale',[1,1,1])); assert 'rotation' not in q; L[:3,3]=q.get('translation',[0,0,0])
        M=M@L
        if 'mesh' in q:
            p=j['meshes'][q['mesh']]['primitives'][0]; at=p['attributes']; e=q['extras']; P=acc(at['POSITION'])@M[:3,:3].T+M[:3,3]; N=acc(at['NORMAL']); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
            out.append(dict(name=e['name'],layer=e['layer'],side=e['side'],tissue=e.get('tissue'),P=P,N=N,C=acc(at['COLOR_0'])[:,:3],I=acc(p['indices']).astype(int).reshape(-1,3)))
        for c in q.get('children',[]): di(c,M)
    for r in j['scenes'][0]['nodes']: di(r,np.eye(4))
    return out
