import pandas as pd
import numpy as np
NUM=['age','balance','pdays','previous']
CAT=['job','marital','education','default','housing','loan','poutcome']
RAW=NUM+CAT
NEW=['creditos_activos','saldo_negativo','contacto_previo']
def add_features(X):
    X=X.copy()
    X['creditos_activos']=X.housing.eq('yes').astype(int)+X.loan.eq('yes').astype(int)
    X['saldo_negativo']=X.balance.lt(0).astype(int)
    X['contacto_previo']=X.pdays.ge(0).astype(int)
    return X

def validate(df,schema):
    if df.empty: raise ValueError('El archivo no contiene registros.')
    missing=[c for c in RAW if c not in df]
    if missing: raise ValueError('Faltan columnas: '+', '.join(missing))
    df=df[RAW].copy()
    for c in NUM:
        df[c]=pd.to_numeric(df[c],errors='coerce'); lo,hi=schema['ranges'][c]
        if (df[c].isna()|~np.isfinite(df[c])|(df[c]<lo)|(df[c]>hi)|(df[c]%1!=0)).any():
            raise ValueError(f'{c}: ingresa enteros entre {lo} y {hi}.')
    for c in CAT:
        df[c]=df[c].astype('string').str.strip().str.lower()
        if (~df[c].isin(schema['categories'][c])).any(): raise ValueError(f'{c}: valores permitidos: '+', '.join(schema['categories'][c]))
        df[c]=df[c].astype(object)
    if (((df.pdays==-1)&(df.previous>0))|((df.pdays>=0)&(df.previous==0))).any(): raise ValueError('Sin contacto previo: pdays=-1 y previous=0; con contacto previo: días ≥0 y previous>0.')
    return df
