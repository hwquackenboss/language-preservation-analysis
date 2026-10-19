import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import reverse_geocode
import scipy
import matplotlib.pyplot as plt
from dash import Dash, Input, Output, callback, dash_table, dcc, html
from sqlalchemy import create_engine
from dotenv import load_dotenv

os.chdir(os.path.dirname(__file__))


# helper functions
def get_country(lat, lon):
  coordinates = (lat, lon)
  result = reverse_geocode.get(coordinates)
  return result['country_code']

def safe_get_country(row):
  if pd.notna(row['latitude']) and pd.notna(row['longitude']):
    return get_country(row['latitude'], row['longitude'])


# build engine
load_dotenv()
user = os.environ.get('POSTGRES_USER') 
password = os.environ.get('POSTGRES_PASSWORD')  
engine = create_engine(f'postgresql+psycopg2://{user}:{password}@localhost:5432/postgres')


# pull data
region_df = pd.read_sql('select * from language.region', con=engine)
country_df = pd.read_sql('select * from language.country', con=engine)
status_df = pd.read_sql('select * from language.status', con=engine)
languoid_df = pd.read_sql('select * from language.languoid;', con=engine)
language_df = pd.read_sql('select * from language.language;', con=engine)
language_country_df = pd.read_sql('select * from language.language_country', con=engine)
phoneme_df = pd.read_sql('select * from language.phoneme', con=engine)
phoneme_language_df = pd.read_sql('select * from language.phoneme_language', con=engine)


# transform dfs for tabs
map_df = language_df.merge(languoid_df, left_on='language_id', right_on='languoid_id', how='inner')
map_df = map_df.merge(status_df, on='status_id')
# map_df = map_df[~map_df['language_name'].str.contains('Sign ', na=False)]
map_df = map_df[~map_df['language_name'].str.contains('Old ', na=False)]
map_df = map_df[~map_df['language_name'].str.contains('Middle ', na=False)]
map_df = map_df[~map_df['language_name'].str.contains('Ancient ', na=False)]
map_df = map_df[~map_df['language_name'].str.contains('Classic', na=False)]
map_df = map_df[~map_df['language_name'].str.contains('Retired', na=False)]
map_df = map_df[~map_df['status_name'].str.contains('extinct')]

df1_1 = language_df.merge(language_country_df, on='language_id', how='inner')
df1_1 = df1_1.merge(status_df, on='status_id', how='inner')
df1_1 = df1_1.merge(country_df, on='country_id', how='inner')
df1_1 = df1_1[~df1_1['status_name'].str.contains('extinct')]
df1_1 = df1_1[~df1_1['status_name'].str.contains('unknown')]
df2 = df1_1
df4 = df1_1
df1_1 = df1_1.groupby('country_name').filter(lambda x: len(x) >= 5)
df1_2 = df1_1
df1_1 = df1_1.groupby('country_name')['status_id'].mean().reset_index().sort_values('status_id', ascending=False)
# print(df1_1.head(10))

df1_2 = df1_2.groupby('country_name').apply(
  lambda g: (
      (g['status_id'] == 1).sum() / denom 
      if (denom := g['status_id'].between(2, 6).sum()) > 0 
      else np.nan
    )
).reset_index(name='safe_to_nonsafe_ratio')
df1_2['safe_to_nonsafe_ratio'] = df1_2['safe_to_nonsafe_ratio'].replace([np.inf, -np.inf], np.nan)
df1_2 = df1_2.sort_values('safe_to_nonsafe_ratio', ascending=True)
# print(df1_2.head(10))


df2 = df2.merge(region_df, on='region_id', how='inner')
df2_2 = pd.crosstab(
    df2['region_name'], 
    df2['status_id'], 
    normalize='index',
) * 100
df2_2 = df2_2.round(1)
df2 = df2.groupby('region_name')['status_id'].value_counts().unstack(fill_value=0).reset_index()
# print(df2.head(20))
# print(df2_2.head(20))


df3 = language_df.dropna(subset='speaker_count')
df3 = df3[['speaker_count', 'status_id']]
# print(df3.corr())
# print(scipy.stats.spearmanr(df3['speaker_count'], df3['status_id']))


df4['is_isolate'] = df4['family'].isna()
df4['is_endangered'] = df4['status_id'].between(2,6)
df4 = df4[['language_id', 'language_name', 'status_id', 'is_isolate', 'is_endangered']]
df4 = df4.groupby('is_isolate').agg(
  total_languages=('status_id', 'count'),
  endangered_count=('is_endangered', 'sum'),
  safe_count=('status_id', lambda x: (x == 1).sum())
).reset_index()
df4['endangerment_rate'] = (df4['endangered_count'] / df4['total_languages'] * 100).round(1)


df5 = language_df.merge(languoid_df, left_on='language_id', right_on='languoid_id', how='inner')
df5 = df5.dropna(subset='latitude').dropna(subset='longitude')
df5 = df5['latitude']
# print(df5)


df6 = (
  language_df
  .merge(phoneme_language_df, on='language_id', how='left')
  .merge(phoneme_df, on='phoneme_id', how='outer')
)
df6 = df6.drop_duplicates(subset=['language_id', 'phoneme_id'])
df6 = df6.groupby('language_name')['phoneme_id'].count().reset_index(name='inventory_size')
df6 = df6[df6['inventory_size'] != 0]
df6 = df6.sort_values('inventory_size')
df6 = df6.merge(language_df[['language_name', 'speaker_count']], on='language_name', how='inner')
df6 = df6[['inventory_size', 'speaker_count']]
# print(df6.corr())
# print(scipy.stats.spearmanr(df6['speaker_count'], df6['inventory_size']))


df7 = (
  country_df
  .merge(language_country_df, on='country_id', how='inner')
  .merge(language_df, on='language_id', how='inner')
)
print(df7)

# graphics utility
status_color_map = {
  'unknown': '#333333',
  'safe': 'green',
  'vulnerable': '#bafc03',
  'endangered': 'yellow',
  'severely endangered': 'orange',
  'moribund': '#fc5203',
  'extinct': 'red'
}


# graphics
map = px.scatter_map(
  map_df,
  lat='latitude',
  lon='longitude',
  hover_name='languoid_name',
  hover_data=['speaker_count'],
  color="status_name", 
  color_discrete_map=status_color_map,
  zoom=3,
  height=1000,
)
map.update_layout(map_style="dark", margin={"r": 0, "t": 0, "l": 0, "b": 0})


fig = go.Figure(data=[go.Histogram(
  x=df5,
  xbins=dict(
    start=-90,
    end=90,
    size=5 
  ),
  marker_color='skyblue',
  marker_line_color='black',
  marker_line_width=1
)])

fig.update_layout(
  title='Language Distribution by 5-Degree Latitude Bins',
  xaxis_title='Latitude',
  yaxis_title='Number of Languages',
  bargap=0.05,
  template='plotly_white'
)

cormax = px.imshow(
  df7.select_dtypes(include="number").corr(),
  color_continuous_scale="RdBu",
  zmin=-1,
  zmax=1,
  title="Correlation Matrix Heatmap"
)

# dcc
table_company = dash_table.DataTable(
  data=language_df.to_dict('records'), # type: ignore[arg-type]
  page_size=25, 
  sort_action='native')

latitude_histogram = dcc.Graph(
  id='latitude-histogram-chart',
  figure=fig
)

cormax_graph = dcc.Graph(
  id='correlation-matrix',
  figure=cormax
)


# build app
app = Dash()
app.layout = [dcc.Graph(id='map-graph', figure=map), latitude_histogram, cormax_graph]


if __name__ == '__main__':
  app.run(debug=True)