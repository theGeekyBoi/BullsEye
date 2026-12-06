"""Tiny neural stack and convex gate, trained on chronological OOF forecasts."""
import numpy as np
from sklearn.preprocessing import StandardScaler
from .common import SEED


def fit_fusion(kind,price,news,count,age,y):
    import torch
    torch.manual_seed(SEED);torch.set_num_threads(4)
    x=features(price,news,count,age)
    scaler=StandardScaler().fit(x)
    xx=torch.tensor(scaler.transform(x),dtype=torch.float32)
    pp=torch.tensor(np.asarray(price)*100,dtype=torch.float32)
    nn=torch.tensor(np.asarray(news)*100,dtype=torch.float32)
    yy=torch.tensor(np.asarray(y)*100,dtype=torch.float32)
    network=torch.nn.Sequential(torch.nn.Linear(x.shape[1],8),torch.nn.Tanh(),torch.nn.Linear(8,1))
    optimizer=torch.optim.Adam(network.parameters(),lr=.005,weight_decay=.01)
    losses=[]
    for epoch in range(200):
        raw=network(xx).squeeze(1)
        predicted=raw if kind=='neural' else torch.sigmoid(raw)*pp+(1-torch.sigmoid(raw))*nn
        loss=((predicted-yy)**2).mean()
        optimizer.zero_grad();loss.backward();optimizer.step()
        if epoch%20==0: losses.append({'epoch':epoch,'mse_pp_squared':float(loss.detach())})
    return {'kind':kind,'scaler':scaler,
        'w1':network[0].weight.detach().numpy(),'b1':network[0].bias.detach().numpy(),
        'w2':network[2].weight.detach().numpy(),'b2':network[2].bias.detach().numpy(),
        'epochs':200,'seed':SEED,'hidden_units':8,'learning_rate':.005,'weight_decay':.01,
        'training_losses':losses,'training_rows':len(y)}


def features(price,news,count,age):
    p=np.asarray(price)*100;n=np.asarray(news)*100
    return np.column_stack([p,n,np.abs(p-n),np.log1p(count),age])


def predict_fusion(bundle,price,news,count,age):
    price=np.asarray(price,dtype=float);news=np.asarray(news,dtype=float)
    ok=np.isfinite(news);output=price.copy();weights=np.ones(len(price))
    if not ok.any(): return output,weights
    x=bundle['scaler'].transform(features(price[ok],news[ok],np.asarray(count)[ok],np.asarray(age)[ok]))
    raw=(np.tanh(x@bundle['w1'].T+bundle['b1'])@bundle['w2'].T+bundle['b2']).ravel()
    if bundle['kind']=='neural': output[ok]=raw/100;weights[ok]=np.nan
    else:
        weight=1/(1+np.exp(-np.clip(raw,-30,30)))
        output[ok]=weight*price[ok]+(1-weight)*news[ok];weights[ok]=weight
    return output,weights
