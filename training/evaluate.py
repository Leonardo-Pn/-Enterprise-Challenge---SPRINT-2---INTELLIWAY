import json, pandas as pd, joblib
from sklearn.metrics import precision_score,recall_score,f1_score,roc_auc_score,confusion_matrix,roc_curve
from baselines.rules import score as rule_score
import argparse

def metrics(y,scores,threshold=.5):
 pred=[int(s>=threshold) for s in scores]
 return {'precision':precision_score(y,pred,zero_division=0),'recall':recall_score(y,pred,zero_division=0),'f1':f1_score(y,pred,zero_division=0),'auc':roc_auc_score(y,scores) if len(set(y))>1 else None,'confusion_matrix':confusion_matrix(y,pred).tolist()}

def write_roc_svg(curves,path):
 colors={'rules':'#d97706','tfidf_logreg':'#2563eb','api_combined':'#059669'}
 parts=['<svg xmlns="http://www.w3.org/2000/svg" width="560" height="540" viewBox="0 0 560 540">',
        '<rect width="100%" height="100%" fill="white"/>','<text x="280" y="24" text-anchor="middle" font-family="sans-serif" font-size="16">ROC on validation split</text>',
        '<path d="M60 480H510 M60 480V40" stroke="#333" fill="none"/>','<path d="M60 480L510 40" stroke="#aaa" stroke-dasharray="5 5"/>',
        '<text x="285" y="525" text-anchor="middle" font-family="sans-serif">False positive rate</text>',
        '<text x="18" y="260" transform="rotate(-90 18 260)" text-anchor="middle" font-family="sans-serif">True positive rate</text>']
 for index,(name,curve) in enumerate(curves.items()):
  points=' '.join(f'{60+450*x:.1f},{480-440*y:.1f}' for x,y in zip(curve['fpr'],curve['tpr']))
  parts.append(f'<polyline points="{points}" fill="none" stroke="{colors[name]}" stroke-width="2"/>')
  parts.append(f'<text x="330" y="{55+20*index}" fill="{colors[name]}" font-family="sans-serif" font-size="12">{name}</text>')
 parts.append('</svg>')
 from pathlib import Path
 Path(path).write_text('\n'.join(parts),encoding='utf-8')
if __name__=='__main__':
 p=argparse.ArgumentParser(); p.add_argument('--data',default='datasets/ptbr_v1.csv'); p.add_argument('--model',default='models/tfidf_v1.joblib'); a=p.parse_args()
 df=pd.read_csv(a.data); model=joblib.load(a.model)
 test=df[df.split=='test']; y=test.label.astype(int).tolist(); scores=model.predict_proba(test.text)[:,1].tolist()
 rule_scores=[rule_score(text) for text in test.text]
 api_scores=[max(float(prob),min(1.0,.65*rule_score(text))) for text,prob in zip(test.text,scores)]
 validation=df[df.split=='validation']; vy=validation.label.astype(int).tolist()
 validation_tfidf=model.predict_proba(validation.text)[:,1].tolist()
 validation_rules=[rule_score(text) for text in validation.text]
 api_validation=[max(float(prob),min(1.0,.65*rule_score(text))) for text,prob in zip(validation.text,validation_tfidf)]
 hard=df[(df.split=='hard_negative') & (df.label==0)]
 hard_tfidf=model.predict_proba(hard.text)[:,1].tolist() if len(hard) else []
 hard_rules=[rule_score(text) for text in hard.text]
 hard_api=[max(float(prob),min(1.0,.65*rule_score(text))) for text,prob in zip(hard.text,hard_tfidf)]
 def roc(scores):
  fpr,tpr,ts=roc_curve(vy,scores)
  return {'fpr':fpr.tolist(),'tpr':tpr.tolist(),'thresholds':[float(x) if x!=float('inf') else None for x in ts]}
 thresholds=[0.25,.4,.5,.65,.75,.9]
 roc_curves={'rules':roc(validation_rules),'tfidf_logreg':roc(validation_tfidf),'api_combined':roc(api_validation)}
 write_roc_svg(roc_curves,'docs/roc_curve.svg')
 results={'data':a.data,'test_split':'test','test_count':len(y),
 'baseline_metrics_test_threshold_0_5':{'rules':metrics(y,rule_scores,.5),'tfidf_logreg':metrics(y,scores,.5)},
 'api_combined_test_threshold_0_5':metrics(y,api_scores,.5),
 'api_combined_test_at_block_threshold_0_75':metrics(y,api_scores,.75),
 'validation_roc':roc_curves,
 'hard_negative_split':'hard_negative','hard_negative_count':len(hard_api),
 'hard_negative_fpr_by_threshold':{name:{str(t):sum(s>=t for s in ss)/len(ss) if ss else None for t in thresholds} for name,ss in {'rules':hard_rules,'tfidf_logreg':hard_tfidf,'api_combined':hard_api}.items()}}
 print(json.dumps(results,ensure_ascii=False,indent=2)); open('docs/evaluation_results.json','w',encoding='utf-8').write(json.dumps(results,ensure_ascii=False,indent=2))
