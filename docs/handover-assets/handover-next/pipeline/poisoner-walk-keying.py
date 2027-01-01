import numpy as np
from PIL import Image

def key_magenta(im_rgb):
    a=np.asarray(im_rgb.convert('RGB')).astype(np.float32)
    r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    score=np.minimum(r,b)-g  # magenta high, character colours negative
    alpha=np.clip((95.0-score)/65.0,0,1)*255.0
    # despill: any positive magenta excess on kept pixels is contamination
    excess=np.maximum(score,0)
    r2=r-excess
    b2=b-excess
    out=np.dstack([np.clip(r2,0,255),g,np.clip(b2,0,255),alpha]).astype(np.uint8)
    return Image.fromarray(out,'RGBA')
