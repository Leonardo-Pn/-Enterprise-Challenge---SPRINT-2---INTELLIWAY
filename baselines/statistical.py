from pathlib import Path
import hashlib, json
import joblib
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

def build_pipeline():
    return Pipeline([('tfidf',TfidfVectorizer(ngram_range=(1,2), min_df=1, strip_accents='unicode')),
                    ('clf',LogisticRegression(class_weight='balanced', max_iter=1000, random_state=42))])

def train(csv_path: str, output_path: str):
    import pandas as pd
    df=pd.read_csv(csv_path)
    train=df[df['split']=='train']
    validation=df[df['split']=='validation']
    if train.empty or validation.empty or set(train['label'].astype(int))!={0,1}:
        raise ValueError('Dataset must have train and validation splits and both labels in train.')
    model=build_pipeline().fit(train['text'], train['label'].astype(int))
    Path(output_path).parent.mkdir(parents=True,exist_ok=True)
    joblib.dump(model,output_path)
    digest=hashlib.sha256(Path(csv_path).read_bytes()).hexdigest()
    manifest={'model_version':'tfidf-logreg-v1','dataset_path':str(csv_path),'dataset_sha256':digest,
              'training_split':'train','training_rows':len(train),'validation_rows':len(validation),
              'seed':42,'tfidf':{'ngram_range':[1,2],'min_df':1,'strip_accents':'unicode'},
              'classifier':{'name':'LogisticRegression','class_weight':'balanced','max_iter':1000}}
    Path(output_path).with_suffix('.manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    return model
