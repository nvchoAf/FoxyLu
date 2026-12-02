"""Comprobaciones locales del pipeline y sus archivos exportados."""
from pathlib import Path
import json, joblib, pandas as pd, numpy as np
from sklearn.metrics import confusion_matrix, f1_score, recall_score, precision_score, roc_auc_score
from features import validate
A=Path(__file__).resolve().parent/'artifacts'
m=json.loads((A/'metrics.json').read_text(encoding='utf-8'))
model=joblib.load(A/'pipeline.joblib'); data=pd.read_csv(A/'predictions.csv'); pred=(data.score>=.5).astype(int)
assert confusion_matrix(data.real,pred,labels=[0,1]).tolist()==m['cm']
for k,val in {'f1':f1_score(data.real,pred),'recall':recall_score(data.real,pred),'precision':precision_score(data.real,pred),'auc':roc_auc_score(data.real,data.score)}.items():
    assert np.isclose(val,m['metrics']['Boosting balanceado'][k])
ex=pd.read_csv(A/'ejemplo.csv'); print('Predicción válida:',model.predict_proba(validate(ex,m['schema']))[:,1])
for bad in [ex.drop(columns='age'),ex.assign(age='abc'),ex.iloc[:0],ex.assign(pdays=-1,previous=3)]:
    try: validate(bad,m['schema'])
    except ValueError as e: print('Error detectado:',e)
    else: raise AssertionError('Se aceptó una entrada inválida')
for age in data.edad.unique():
    s=data[data.edad==age]; assert (s.score>=.3).sum()>=(s.score>=.7).sum()
print('Métricas, predicción, errores y lógica de filtros: comprobados.')
