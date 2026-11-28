import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import requests
from io import StringIO
from datetime import datetime, timezone

st.set_page_config(page_title='NASA Exoplanet Explorer', page_icon='🪐', layout='wide')
API = 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync'
COLUMNS = ['pl_name','hostname','sy_snum','st_spectype','sy_pnum','pl_bmasse','pl_dens','pl_rade','pl_orbeccen','pl_orbper','pl_orbsmax','discoverymethod']
QUERY = 'SELECT ' + ','.join(COLUMNS) + ' FROM ps WHERE default_flag=1'
GROUPS = ['Single-planet','Multiplanet']
COLORS = dict(zip(GROUPS,['#3B82F6','darkorange']))
METRICS = {'Mass (Earth masses)':'pl_bmasse','Radius (Earth radii)':'pl_rade','Orbital period (days)':'pl_orbper','Orbital eccentricity':'pl_orbeccen','Orbital distance (AU)':'pl_orbsmax'}

@st.cache_data(ttl=3600, show_spinner='Retrieving NASA archive data...')
def load_data():
    response = requests.get(API, params={'query':QUERY,'format':'csv'}, timeout=90)
    response.raise_for_status()
    df = pd.read_csv(StringIO(response.text))
    if not set(COLUMNS).issubset(df.columns) or df.empty:
        raise ValueError('NASA returned an empty or unexpected response.')
    if df.pl_name.isna().any() or df.pl_name.duplicated().any():
        raise ValueError('Planet names are missing or duplicated in the default records.')
    for col in ['sy_pnum','sy_snum','pl_dens',*METRICS.values()]:
        df[col] = pd.to_numeric(df[col], errors='coerce').replace([np.inf,-np.inf],np.nan)
    df = df[df.sy_pnum.ge(1) & df.sy_pnum.mod(1).eq(0)].copy()
    df['system_type'] = np.where(df.sy_pnum.eq(1),GROUPS[0],GROUPS[1])
    df['discoverymethod'] = df.discoverymethod.fillna('Unknown')
    return df, datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')

def valid_measurements(df, col):
    mask = df[col].ge(0) & df[col].lt(1) if col == 'pl_orbeccen' else df[col].gt(0)
    return df.loc[mask].copy()

st.title('NASA Exoplanet Explorer')
st.markdown('**Research question:** Do exoplanets in multiplanet systems exhibit different physical and orbital characteristics compared with those in single-planet systems?')
if st.sidebar.button('Refresh NASA data'):
    load_data.clear()
try:
    planets, fetched = load_data()
except Exception as exc:
    st.error(f'Unable to retrieve or validate NASA data: {exc}')
    st.info('Check your connection and use Refresh NASA data to retry.')
    st.stop()
st.caption(f'NASA Exoplanet Archive • Planetary Systems (ps) • Default records • Retrieved {fetched}')
st.sidebar.header('Explore the data')
groups = st.sidebar.multiselect('System type', GROUPS, default=GROUPS)
methods = sorted(planets.discoverymethod.unique())
chosen = st.sidebar.multiselect('Discovery methods', methods, default=methods)
label = st.sidebar.selectbox('Planetary characteristic', list(METRICS))
col = METRICS[label]
log = st.sidebar.checkbox('Logarithmic measurement axis', value=col!='pl_orbeccen', disabled=col=='pl_orbeccen') and col!='pl_orbeccen'
filtered = planets[planets.system_type.isin(groups) & planets.discoverymethod.isin(chosen)].copy()
if filtered.empty:
    st.warning('No planets match these filters. Select at least one system type and discovery method.')
    st.stop()
valid = valid_measurements(filtered,col)
a,b,c,d = st.columns(4)
a.metric('Archive planets',f'{len(planets):,}')
b.metric('Filtered planets',f'{len(filtered):,}')
c.metric('Usable measurements',f'{len(valid):,}')
d.metric('Excluded measurements',f'{100*(1-len(valid)/len(filtered)):.1f}%')
compare, discovery, relationships, data = st.tabs(['Characteristic comparison','Discovery methods','Mass vs radius','Data and quality'])
style = dict(color='system_type',color_discrete_map=COLORS,category_orders={'system_type':GROUPS})
with compare:
    st.subheader(label)
    if valid.empty:
        st.warning('No usable measurements for this selection.')
    else:
        summary = valid.groupby('system_type')[col].agg(['count','mean','median','std','min','max']).reindex(groups).dropna(subset=['count'])
        st.dataframe(summary.style.format(precision=3),use_container_width=True)
        st.plotly_chart(px.box(valid,x='system_type',y=col,points='outliers',log_y=log,hover_name='pl_name',labels={col:label,'system_type':'System type'},**style),use_container_width=True)
        valid = valid.sort_values('pl_name').assign(planet_id=lambda x: np.arange(1,len(x)+1))
        st.plotly_chart(px.scatter(valid,x='planet_id',y=col,log_y=log,hover_name='pl_name',hover_data=['hostname','discoverymethod'],labels={col:label,'planet_id':'Display index','system_type':'System type'},**style),use_container_width=True)
        st.caption('The display index is arbitrary and does not represent time or a physical measurement.')
with discovery:
    st.subheader('Discovery method distribution')
    counts = pd.crosstab(filtered.discoverymethod,filtered.system_type)
    percentages = counts.div(counts.sum(axis=0),axis=1)*100
    st.dataframe(counts,use_container_width=True)
    percentages = percentages.rename_axis(columns='system_type').reset_index().melt(id_vars='discoverymethod',value_name='Percentage')
    st.plotly_chart(px.bar(percentages,x='discoverymethod',y='Percentage',barmode='group',**style),use_container_width=True)
    st.caption('Percentages are calculated within each filtered system type; selecting methods changes the denominator.')
    st.subheader('Mass comparison by discovery method')
    mass = valid_measurements(filtered,'pl_bmasse')
    if mass.empty:
        st.info('No usable mass estimates.')
    else:
        summary = mass.groupby(['discoverymethod','system_type']).pl_bmasse.agg(['count','median']).reset_index()
        st.dataframe(summary,use_container_width=True)
        st.plotly_chart(px.bar(summary,x='discoverymethod',y='median',barmode='group',log_y=True,hover_data=['count'],labels={'median':'Median mass (Earth masses)'},**style),use_container_width=True)
with relationships:
    st.subheader('Planet mass and radius')
    paired = valid_measurements(valid_measurements(filtered,'pl_bmasse'),'pl_rade')
    if paired.empty:
        st.info('No planets have both usable measurements.')
    else:
        st.caption(f'{len(paired):,} planets have both measurements.')
        st.plotly_chart(px.scatter(paired,x='pl_rade',y='pl_bmasse',log_x=True,log_y=True,hover_name='pl_name',hover_data=['hostname','discoverymethod'],labels={'pl_rade':'Radius (Earth radii)','pl_bmasse':'Mass (Earth masses)'},**style),use_container_width=True)
with data:
    st.subheader('Measurement availability')
    quality = pd.DataFrame([{'Measurement':name,'Missing':int(filtered[key].isna().sum()),'Usable':len(valid_measurements(filtered,key)),'Excluded (%)':100*(1-len(valid_measurements(filtered,key))/len(filtered))} for name,key in METRICS.items()])
    st.dataframe(quality,use_container_width=True)
    st.dataframe(filtered,use_container_width=True)
    st.download_button('Download filtered data (CSV)',filtered.to_csv(index=False),'filtered_exoplanets.csv','text/csv')
with st.expander('Methodology, source and limitations'):
    st.write('One default parameter record per planet is requested. Single-planet means one confirmed planet; multiplanet means two or more. Unknown or invalid planet counts are excluded. Missing measurements are excluded separately for each analysis. Positive values are required except eccentricity, which allows zero and must be below one. Outliers are retained.')
    st.write('Detection bias, missing measurements, related planets within a host system and projected orbital separations can affect comparisons. Mass estimates can include minimum masses. Results are descriptive, not causal. Live data may differ from the notebook snapshot.')
    st.code(QUERY,language='sql')
    st.markdown('[NASA Exoplanet Archive TAP documentation](https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html) · [Column definitions](https://exoplanetarchive.ipac.caltech.edu/docs/API_TD_columns.html)')
