"""Frozen FinBERT inference on unique headlines; no outcome labels are used."""
import os
os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING','1')
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
import time
import numpy as np
import pandas as pd
from .common import CACHE, OUT, SEED, digest, event, write_json


def score_headlines(batch_size=64):
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    from huggingface_hub import model_info
    source = CACHE/'headlines.parquet'
    docs = pd.read_parquet(source)
    target = CACHE/'finbert_scores.parquet'
    if target.exists():
        saved = pd.read_parquet(target)
        if len(saved)==len(docs) and saved.headline.equals(docs.headline):
            event('finbert','Reused exact headline sentiment cache',headlines=len(docs)); return
        raise ValueError('FinBERT cache belongs to different headline inputs')
    torch.manual_seed(SEED)
    torch.set_num_threads(4)
    revision = model_info('ProsusAI/finbert').sha
    tokenizer = AutoTokenizer.from_pretrained('ProsusAI/finbert',revision=revision)
    model = AutoModelForSequenceClassification.from_pretrained('ProsusAI/finbert',revision=revision)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = model.to(device).eval()
    if device=='cuda': model.half()
    labels = {str(v).lower():int(k) for k,v in model.config.id2label.items()}
    started=time.monotonic(); scores=[]
    event('finbert','Started frozen headline sentiment extraction',headlines=len(docs),revision=revision,device=device)
    for start in range(0,len(docs),batch_size):
        batch=tokenizer(docs.headline.iloc[start:start+batch_size].tolist(),padding=True,truncation=True,max_length=128,return_tensors='pt')
        batch={k:v.to(device) for k,v in batch.items()}
        with torch.inference_mode(): prob=torch.softmax(model(**batch).logits.float(),dim=-1).cpu().numpy()
        scores.append(prob[:,[labels['positive'],labels['negative'],labels['neutral']]])
        if start % (batch_size*100)==0:
            print(f'FinBERT {min(start+batch_size,len(docs))}/{len(docs)} ({time.monotonic()-started:.1f}s)',flush=True)
    result=docs.copy()
    result[['positive','negative','neutral']]=np.vstack(scores)
    result.to_parquet(target,index=False)
    write_json(OUT/'finbert_manifest.json',{'model':'ProsusAI/finbert','revision':revision,
        'headlines':len(docs),'headline_cache_sha256':digest(source),'scores_sha256':digest(target),
        'batch_size':batch_size,'max_tokens':128,'device':device,'half_precision':device=='cuda',
        'seconds':time.monotonic()-started,'trainable_finbert_parameters':0,'id2label':model.config.id2label})
    event('finbert','Finished frozen sentiment extraction',seconds=time.monotonic()-started,headlines=len(docs))


if __name__=='__main__': score_headlines()
