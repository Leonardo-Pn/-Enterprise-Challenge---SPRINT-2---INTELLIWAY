"""Fine-tuning opt-in script. Heavy dependencies and GPU/CPU resources required.
Use only approved, documented training data; do not train on test split.
"""
import argparse, hashlib, json, pandas as pd
from pathlib import Path
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer
from peft import LoraConfig, TaskType, get_peft_model

def main():
 p=argparse.ArgumentParser(); p.add_argument('--data',default='datasets/ptbr_v1.csv'); p.add_argument('--base',default='microsoft/mdeberta-v3-base'); p.add_argument('--output',default='models/deberta-lora-v1'); p.add_argument('--seed',type=int,default=42); p.add_argument('--epochs',type=int,default=3); args=p.parse_args()
 df=pd.read_csv(args.data)
 if not {'text','label','split'}.issubset(df.columns): raise ValueError('Dataset precisa conter text, label e split.')
 tr=df[df.split=='train'][['text','label']].rename(columns={'label':'labels'}); va=df[df.split=='validation'][['text','label']].rename(columns={'label':'labels'})
 if tr.empty or va.empty or set(tr.labels.astype(int))!={0,1}: raise ValueError('Treino e validacao devem conter exemplos das duas classes.')
 tok=AutoTokenizer.from_pretrained(args.base)
 def enc(batch): return tok(batch['text'],truncation=True,padding='max_length',max_length=256)
 train_ds=Dataset.from_pandas(tr,preserve_index=False).map(enc,batched=True); val_ds=Dataset.from_pandas(va,preserve_index=False).map(enc,batched=True)
 model=AutoModelForSequenceClassification.from_pretrained(args.base,num_labels=2)
 peft=get_peft_model(model,LoraConfig(task_type=TaskType.SEQ_CLS,r=8,lora_alpha=16,lora_dropout=.1,target_modules=['query_proj','value_proj']))
 args_train=TrainingArguments(output_dir=args.output,eval_strategy='epoch',save_strategy='epoch',learning_rate=2e-5,num_train_epochs=args.epochs,per_device_train_batch_size=8,per_device_eval_batch_size=8,weight_decay=.01,logging_steps=10,load_best_model_at_end=True,metric_for_best_model='eval_loss',report_to='none',seed=args.seed,data_seed=args.seed)
 Trainer(model=peft,args=args_train,train_dataset=train_ds,eval_dataset=val_ds,tokenizer=tok).train(); peft.save_pretrained(args.output); tok.save_pretrained(args.output)
 source=Path(args.data).read_bytes(); Path(args.output).mkdir(parents=True,exist_ok=True)
 Path(args.output,'training_manifest.json').write_text(json.dumps({'model_version':'deberta-lora-v1','base_model':args.base,'dataset_path':args.data,'dataset_sha256':hashlib.sha256(source).hexdigest(),'splits':['train','validation'],'seed':args.seed,'epochs':args.epochs,'learning_rate':2e-5,'batch_size':8,'max_length':256,'lora':{'r':8,'alpha':16,'dropout':0.1,'target_modules':['query_proj','value_proj']}},ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__': main()
