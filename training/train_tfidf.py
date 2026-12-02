import argparse
from baselines.statistical import train
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('--data',default='datasets/ptbr_v1.csv'); p.add_argument('--output',default='models/tfidf_v1.joblib'); a=p.parse_args(); train(a.data,a.output); print('Modelo salvo em',a.output)
