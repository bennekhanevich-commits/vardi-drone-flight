import torch,numpy as np,cv2
_cu=torch._C.CompilationUnit();L=torch._C.import_ir_module(_cu,'../ai/big-lama.pt',torch.device('cpu'),{},False)
try:L.train(False)
except Exception:pass
_f=L._get_method('forward') if hasattr(L,'_get_method') else L.forward
def lama(img,m):  # bgr uint8, mask uint8
    H,W=m.shape;ph,pw=-H%8,-W%8;i=np.pad(img,((0,ph),(0,pw),(0,0)),'symmetric')[...,::-1].copy();q=np.pad(m,((0,ph),(0,pw)),'symmetric')
    with torch.no_grad():o=_f(torch.from_numpy(i).permute(2,0,1)[None].float()/255,torch.from_numpy((q>0).astype(np.float32))[None,None])[0]
    return (o.permute(1,2,0).numpy()*255).clip(0,255).astype(np.uint8)[:H,:W,::-1]
