"""Frozen semantic embeddings retain more information than three sentiment scores."""
import os
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
import json
import time
import numpy as np
import pandas as pd
from .common import CACHE,OUT,event,write_json,digest

REVISIONS={
    'sentence-transformers/all-MiniLM-L6-v2':'1110a243fdf4706b3f48f1d95db1a4f5529b4d41',
    'ProsusAI/finbert':'0bc2ac10dda6929bcb1f77ccc43c7ec5c424f031',
}


def encode():
    import torch
    from transformers import AutoTokenizer,AutoModel,AutoModelForSequenceClassification
    docs=pd.read_parquet(CACHE/'texts.parquet');torch.set_num_threads(4)
    device='cuda' if torch.cuda.is_available() else 'cpu'
    manifest_path=OUT/'encoder_manifest.json'
    previous=json.loads(manifest_path.read_text())['encoders'] if manifest_path.exists() else []
    manifests={x['kind']:x for x in previous};changed=False
    for kind,name in [('semantic','sentence-transformers/all-MiniLM-L6-v2'),('sentiment','ProsusAI/finbert')]:
        target=CACHE/f'{kind}.npy'
        if target.exists():
            if len(np.load(target,mmap_mode='r'))!=len(docs): raise ValueError('Embedding cache row mismatch')
            continue
        revision=REVISIONS[name];tokenizer=AutoTokenizer.from_pretrained(name,revision=revision)
        factory=AutoModel if kind=='semantic' else AutoModelForSequenceClassification
        model=factory.from_pretrained(name,revision=revision).to(device).eval()
        if device=='cuda': model.half()
        dim=384 if kind=='semantic' else 3
        arr=np.lib.format.open_memmap(CACHE/f'{kind}.partial.npy',mode='w+',dtype='float32',shape=(len(docs),dim))
        started=time.monotonic();event('encode','Started frozen '+kind,model=name,revision=revision,texts=len(docs))
        for start in range(0,len(docs),128):
            batch=tokenizer(docs.text.iloc[start:start+128].tolist(),padding=True,truncation=True,max_length=192,return_tensors='pt')
            batch={k:v.to(device) for k,v in batch.items()}
            with torch.inference_mode():
                output=model(**batch)
                if kind=='semantic':
                    mask=batch['attention_mask'].unsqueeze(-1)
                    value=(output.last_hidden_state.float()*mask).sum(1)/mask.sum(1).clamp(min=1)
                    value=torch.nn.functional.normalize(value,p=2,dim=1)
                else:
                    ids={v.lower():int(k) for k,v in model.config.id2label.items()}
                    value=torch.softmax(output.logits.float(),dim=-1)[:,[ids['positive'],ids['negative'],ids['neutral']]]
            arr[start:start+len(value)]=value.cpu().numpy()
            if start%(128*250)==0: print(f'{kind} {start}/{len(docs)} ({time.monotonic()-started:.0f}s)',flush=True)
        arr.flush();del arr;del model
        (CACHE/f'{kind}.partial.npy').replace(target)
        record={'kind':kind,'model':name,'revision':revision,'max_tokens':192,'text_rows':len(docs),'seconds':time.monotonic()-started,'output_sha256':digest(target)}
        manifests[kind]=record;changed=True;event('encode','Finished '+kind,**record)
        if device=='cuda': torch.cuda.empty_cache()
    if changed: write_json(OUT/'encoder_manifest.json',{'encoders':list(manifests.values()),'text_sha256':digest(CACHE/'texts.parquet')})


if __name__=='__main__': encode()
