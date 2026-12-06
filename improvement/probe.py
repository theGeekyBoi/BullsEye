"""One bounded check for a later dated news source; no forecast outcomes read."""
import requests
from .common import CACHE,event,write_json


def main():
    result={}
    for dataset in ['edaschau/financial_news','danidanou/Reuters_Financial_News']:
        r=requests.get('https://huggingface.co/api/datasets/'+dataset+'/tree/main',timeout=40)
        files=[{'path':v.get('path'),'size':v.get('size')} for v in r.json()] if r.ok else []
        result[dataset]={'status':r.status_code,'files':files}
        print(dataset,r.status_code,files[:10],flush=True)
    r=requests.get('https://datasets-server.huggingface.co/filter',params={
        'dataset':'edaschau/financial_news','config':'default','split':'train',
        'where':'"date_time" >= \'2024-01-01\'','length':3},timeout=60)
    result['later_filter']={'status':r.status_code,'response':r.json() if r.ok else r.text[:300]}
    if r.ok:
        print('Later news matches',r.json().get('num_rows_total'),flush=True)
        print([(x['row'].get('date_time'),x['row'].get('title')) for x in r.json().get('rows',[])],flush=True)
    write_json(CACHE/'later_news_probe.json',result)
    event('data_probe','Checked public later-news availability',status=r.status_code)


if __name__=='__main__': main()
