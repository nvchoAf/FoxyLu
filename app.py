from pathlib import Path
import json
import joblib
import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st
from sklearn.metrics import confusion_matrix, f1_score, recall_score, precision_score
from features import RAW, NUM, CAT, validate

ROOT=Path(__file__).resolve().parent/'artifacts'
st.set_page_config(page_title='Bank Marketing | Grupo 12',page_icon='📊',layout='wide')
@st.cache_resource
def load():
    meta=json.loads((ROOT/'metrics.json').read_text(encoding='utf-8'))
    return meta,joblib.load(ROOT/'pipeline.joblib'),pd.read_csv(ROOT/'predictions.csv'),pd.read_csv(ROOT/'importance.csv')
try:
    meta,model,data,importance=load()
except Exception as e:
    st.error(f'No se pudieron cargar los archivos del modelo. Revisa la carpeta artifacts: {e}')
    st.stop()
st.title('Campañas de depósitos a plazo')
st.caption('Universidad San Sebastián · Introducción a la Ciencia de Datos · Grupo 12')
st.markdown('**Objetivo:** apoyar al jefe de campañas a priorizar clientes antes de iniciar llamadas. Datos históricos de un banco portugués (2008–2010). [Fuente: UCI Bank Marketing](https://doi.org/10.24432/C5K306).')
st.subheader('Evaluación oficial · prueba reservada')
m=meta['metrics']['Boosting balanceado']; cols=st.columns(4)
for col,(label,key) in zip(cols,[('F1 (yes)','f1'),('Recall (yes)','recall'),('Precisión (yes)','precision'),('ROC-AUC','auc')]): col.metric(label,f'{m[key]:.3f}')
st.caption(f"{meta['n_test']:,} registros de prueba · corte 0,50 · sin ajustar con prueba. Meta: F1 ≥ 0,30 y recall ≥ 0,55.")
prev=pd.DataFrame(meta['prev']).set_index('poutcome')
st.info(f"Hallazgo: la suscripción observada fue {prev.loc['success','tasa']:.1f}% cuando la campaña anterior tuvo éxito, frente a {prev.loc['unknown','tasa']:.1f}% con resultado desconocido. Se puede priorizar ese grupo para un piloto, no asumir causalidad.")
tab1,tab2,tab3=st.tabs(['Explorar resultados','Predecir clientes','Interpretación y límites'])
with tab1:
    st.subheader('Exploración de la prueba')
    a,b,c=st.columns(3)
    age=a.multiselect('Tramo de edad',sorted(data.edad.unique()),default=sorted(data.edad.unique()))
    jobs=b.multiselect('Ocupación',sorted(data.ocupacion.unique()),default=sorted(data.ocupacion.unique()))
    threshold=c.slider('Corte de clasificación',.05,.95,.50,.05)
    subset=data[data.edad.isin(age)&data.ocupacion.isin(jobs)].copy()
    if subset.empty: st.warning('No hay registros con estos filtros. Selecciona al menos un tramo y una ocupación.')
    else:
        pred=(subset.score>=threshold).astype(int); real=subset.real
        tn,fp,fn,tp=confusion_matrix(real,pred,labels=[0,1]).ravel()
        cols=st.columns(4)
        cols[0].metric('Registros',len(subset)); cols[1].metric('Contactos sugeridos',int(pred.sum())); cols[2].metric('Recall',f'{recall_score(real,pred,zero_division=0):.3f}' if real.sum() else 'No aplica'); cols[3].metric('Precisión',f'{precision_score(real,pred,zero_division=0):.3f}' if pred.sum() else 'No aplica')
        fig=px.imshow([[tn,fp],[fn,tp]],x=['no','yes'],y=['no','yes'],text_auto=True,color_continuous_scale='Blues',labels={'x':'Clase predicha','y':'Clase real','color':'Registros'},title='Matriz de confusión del segmento')
        st.plotly_chart(fig,use_container_width=True)
        subset['clase real']=subset.real.map({0:'no',1:'yes'})
        fig=px.histogram(subset,x='score',color='clase real',nbins=25,barmode='overlay',opacity=.65,labels={'score':'Score de suscripción'},title='Distribución de scores'); fig.add_vline(x=threshold,line_dash='dash'); fig.update_yaxes(title='Registros'); st.plotly_chart(fig,use_container_width=True)
        st.caption('Mover el corte cambia la cantidad de clientes priorizados y los errores. Esta exploración no sustituye la evaluación oficial ni sirve para reajustar el modelo.')
with tab2:
    st.subheader('Nuevo registro · corte oficial 0,50')
    st.write('Completa los antecedentes conocidos antes de la campaña. El saldo se expresa en euros; pdays = -1 si no hubo contacto previo.')
    schema=meta['schema']; example=pd.read_csv(ROOT/'ejemplo.csv')
    with st.form('nuevo'):
        fields={}; columns=st.columns(3)
        labels={'age':'Edad','balance':'Saldo anual medio (€)','pdays':'Días desde contacto anterior','previous':'Contactos anteriores','job':'Ocupación','marital':'Estado civil','education':'Educación','default':'Mora crediticia','housing':'Crédito hipotecario','loan':'Crédito personal','poutcome':'Resultado previo'}
        for i,k in enumerate(RAW):
            with columns[i%3]:
                if k in NUM: fields[k]=st.number_input(labels[k],value=int(example[k].iloc[0]),step=1,help=f"Rango observado: {schema['ranges'][k]}")
                else:
                    opts=schema['categories'][k]; fields[k]=st.selectbox(labels[k],opts,index=opts.index(example[k].iloc[0]))
        submit=st.form_submit_button('Predecir')
    def predict(frame):
        clean=validate(frame,schema); score=model.predict_proba(clean)[:,1]; return pd.DataFrame({'score':score,'clase':np.where(score>=.5,'yes','no')})
    if submit:
        try:
            result=predict(pd.DataFrame([fields])); st.success(f"Clase: {result.clase.iloc[0]} · score: {result.score.iloc[0]:.3f}")
        except Exception as e: st.error(f'Revisa los datos: {e}')
    st.divider(); st.subheader('Predicción por CSV')
    st.download_button('Descargar ejemplo CSV', (ROOT/'ejemplo.csv').read_bytes(),'ejemplo.csv','text/csv')
    upload=st.file_uploader('Sube CSV con encabezados del ejemplo (coma o punto y coma)',type=['csv'])
    if upload is not None:
        try:
            frame=pd.read_csv(upload,sep=None,engine='python')
            if len(frame)>10000: raise ValueError('Usa hasta 10.000 filas por archivo.')
            result=predict(frame); st.dataframe(result,use_container_width=True); st.download_button('Descargar predicciones',result.to_csv(index=False),'predicciones.csv','text/csv')
        except Exception as e: st.error(f'No se pudo procesar el CSV: {e}. Usa el ejemplo como plantilla.')
with tab3:
    st.subheader('Variables que ayudan a clasificar')
    fig=px.bar(importance.sort_values('f1_drop'),x='f1_drop',y='variable',orientation='h',labels={'f1_drop':'Caída media de F1 al permutar','variable':'Variable original'},title='Importancia por permutación · fold de entrenamiento'); st.plotly_chart(fig,use_container_width=True)
    st.write('Una caída positiva indica que alterar la variable empeoró el F1; no demuestra causalidad. Las variables correlacionadas pueden compartir importancia.')
    st.write('Los datos son antiguos, corresponden a un solo banco y no incluyen identificador de cliente. Los scores ponderados no están calibrados. Se necesita validación temporal, análisis de equidad y un piloto antes de uso real. No se utiliza la duración ni información final de la campaña.')
