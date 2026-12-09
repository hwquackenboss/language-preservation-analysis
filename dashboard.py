import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import reverse_geocode
import scipy
from dash import Dash, Input, Output, dcc, html
from sqlalchemy import create_engine
from dotenv import load_dotenv
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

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


# transform data for the report
map_df = language_df.merge(languoid_df, left_on='language_id', right_on='languoid_id', how='inner')
map_df = map_df.merge(status_df, on='status_id')
map_df = map_df[~map_df['language_name'].str.contains('Old ', na=False)]
map_df = map_df[~map_df['language_name'].str.contains('Middle ', na=False)]
map_df = map_df[~map_df['language_name'].str.contains('Ancient ', na=False)]
map_df = map_df[~map_df['language_name'].str.contains('Classic', na=False)]
map_df = map_df[~map_df['language_name'].str.contains('Retired', na=False)]
map_df = map_df[~map_df['status_name'].str.contains('extinct')]

status_order = status_df.sort_values('status_id')['status_name'].tolist()
status_name_by_id = dict(zip(status_df['status_id'], status_df['status_name']))
status_id_by_name = {name: status_id for status_id, name in status_name_by_id.items()}
safe_id = status_id_by_name.get('safe', 1)
excluded_status_ids = {
  status_id for status_id, name in status_name_by_id.items()
  if name in {'unknown', 'extinct'}
}
eligible_status_ids = set(status_name_by_id) - excluded_status_ids
non_safe_status_ids = eligible_status_ids - {safe_id}
status_color_map = {
  'unknown': '#59636b',
  'safe': '#147d64',
  'vulnerable': '#c6a700',
  'endangered': '#e07a24',
  'severely endangered': '#d84d36',
  'moribund': '#9c3946',
  'extinct': '#292929',
}

country_language_df = (
  language_df
  .merge(language_country_df, on='language_id', how='inner')
  .merge(country_df, on='country_id', how='inner')
  .merge(status_df, on='status_id', how='inner')
)
country_eligible = country_language_df[
  country_language_df['status_id'].isin(eligible_status_ids)
]
country_summary = country_eligible.groupby(
  ['country_id', 'country_name'], as_index=False
).agg(
  language_count=('language_id', 'nunique'),
  mean_status=('status_id', 'mean'),
  non_safe_count=('status_id', lambda values: values.isin(non_safe_status_ids).sum()),
)
country_summary = country_summary[country_summary['language_count'] >= 5].copy()
country_summary['non_safe_ratio'] = (
  country_summary['non_safe_count'] / country_summary['language_count']
)
df1_1 = country_summary.sort_values('mean_status', ascending=False)
df1_2 = country_summary.sort_values('non_safe_ratio', ascending=False)


region_languages = (
  language_df[['language_id', 'status_id']]
  .merge(language_country_df, on='language_id', how='inner')
  .merge(country_df[['country_id', 'region_id']], on='country_id', how='inner')
  .merge(region_df, on='region_id', how='inner')
  .merge(status_df, on='status_id', how='inner')
  .drop_duplicates(['language_id', 'region_name', 'status_id'])
)
df2 = pd.crosstab(region_languages['region_name'], region_languages['status_name'])
df2 = df2.reindex(columns=status_order, fill_value=0)
df2_2 = (
  df2
  .div(
    df2
    .sum(axis=1)
    .replace(0, np.nan), axis=0)
    .mul(100)
    .fillna(0)
    .round(1)
)
region_status_long = (
  df2
  .rename_axis('region_name')
  .reset_index()
  .melt(
    id_vars='region_name', 
    var_name='status_name', 
    value_name='language_count'
  )
)

df3 = (
  language_df
  .merge(status_df, on='status_id', how='inner')
  .dropna(subset=['speaker_count'])
)
df4 = language_df[language_df['status_id'].isin(eligible_status_ids)].copy()
family_sizes = df4.dropna(subset=['family']).groupby('family')['language_id'].nunique()
df4['family_size'] = df4['family'].map(family_sizes)
df4['is_isolate'] = df4['family'].isna()
df4['is_non_safe'] = df4['status_id'].isin(non_safe_status_ids)
df4['family_group'] = pd.cut(
  df4['family_size'],
  bins=[0, 1, 5, 20, np.inf],
  labels=['1', '2-5', '6-20', '21+'],
).astype('object')
df4.loc[df4['is_isolate'], 'family_group'] = 'Isolate'
isolate_summary = df4.groupby('is_isolate').agg(
  language_count=('language_id', 'nunique'),
  non_safe_rate=('is_non_safe', 'mean'),
).reset_index()
isolate_summary['group_name'] = isolate_summary['is_isolate'].map(
  {True: 'Isolate', False: 'Has a family'}
)
family_summary = df4.groupby('family_group', observed=True).agg(
  language_count=('language_id', 'nunique'),
  non_safe_rate=('is_non_safe', 'mean'),
).reset_index()
family_group_order = ['Isolate', '1', '2-5', '6-20', '21+']

# Geographic and phoneme-inventory frames.
df5 = (
  language_df.merge(
    languoid_df[['languoid_id', 'languoid_name', 'latitude', 'longitude']],
    left_on='language_id', right_on='languoid_id', how='inner',
  )
  .dropna(subset=['latitude', 'longitude'])
  .merge(status_df, on='status_id', how='left')
)
df6 = (
  language_df
  .merge(phoneme_language_df, on='language_id', how='left')
  .merge(phoneme_df, on='phoneme_id', how='left')
)
df6 = df6.drop_duplicates(subset=['language_id', 'phoneme_id'])
df6 = df6.groupby('language_id').agg(
  inventory_size=('phoneme_id', 'count'),
  speaker_count=('speaker_count', 'first'),
).reset_index()
df6 = df6[(df6['inventory_size'] > 0) & (df6['speaker_count'] > 0)].copy()

# country indicator rows are reduced to one row per country before correlation
df7 = country_language_df.copy()
country_outcomes = country_eligible.groupby('country_id').agg(
  mean_status=('status_id', 'mean'),
  non_safe_ratio=('status_id', lambda values: values.isin(non_safe_status_ids).mean()),
).reset_index()
q7_country = country_df.merge(country_outcomes, on='country_id', how='inner')
q7_features = [
  'mean_status', 'non_safe_ratio', 'gdp_pc', 'population', 'pop_density',
  'net_migration', 'literacy_rate', 'phones_per_k',
]
q7_correlation = q7_country[q7_features].corr(method='spearman')

language_regions = (
  language_country_df
  .merge(country_df[['country_id', 'region_id']], on='country_id', how='left')
  .merge(region_df, on='region_id', how='left')
  .dropna(subset=['region_name'])
  .groupby('language_id')['region_name']
  .agg(lambda values: values.mode().iloc[0])
  .rename('region_name')
  .reset_index()
)
q8_model_df = (
  language_df
  .merge(
    languoid_df[['languoid_id', 'latitude', 'longitude']],
    left_on='language_id', right_on='languoid_id', how='left',
  )
  .merge(language_regions, on='language_id', how='left')
  .merge(status_df, on='status_id', how='inner')
)
q8_model_df['family'] = q8_model_df['family'].fillna('Unknown')
q8_model_df['region_name'] = q8_model_df['region_name'].fillna('Unknown')
q8_counts = q8_model_df['status_id'].value_counts()
q8_eligible_ids = q8_counts[q8_counts >= 3].index
q8_train_df = q8_model_df[q8_model_df['status_id'].isin(q8_eligible_ids)].copy()
q8_rare_names = [
  status_name_by_id[status_id]
  for status_id in q8_counts[q8_counts < 3].index
]
q8_status_names = [status_name_by_id[status_id] for status_id in sorted(q8_eligible_ids)]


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

q1_choropleth = px.choropleth(
  df1_2,
  locations='country_name',
  locationmode='country names',
  color='non_safe_ratio',
  hover_name='country_name',
  hover_data=['language_count', 'mean_status'],
  color_continuous_scale='YlOrRd',
  title='Share of Non-Safe Languages by Country',
)
q1_choropleth.update_layout(height=760, autosize=True)
q1_bar = px.bar(
  df1_2.head(20).sort_values('non_safe_ratio'),
  x='non_safe_ratio', y='country_name', orientation='h',
  hover_data=['language_count'],
  labels={'non_safe_ratio': 'Non-safe share', 'country_name': 'Country'},
  title='20 Countries with the Highest Non-Safe Share',
)

fig = go.Figure(data=[go.Histogram(
  x=df5['latitude'],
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
q5_geo = px.scatter_geo(
  df5,
  lat='latitude', lon='longitude', color='status_name',
  color_discrete_map=status_color_map,
  hover_name='languoid_name', hover_data=['speaker_count'],
  title='Language Locations and Endangerment Status',
)
q5_geo.update_layout(height=760, autosize=True)

q3_positive_speakers = df3[df3['speaker_count'] > 0].copy()
q3_spearman = scipy.stats.spearmanr(
  np.log10(q3_positive_speakers['speaker_count']),
  q3_positive_speakers['status_id'],
)
q3_scatter = px.scatter(
  q3_positive_speakers,
  x='speaker_count', y='status_name', color='status_name',
  color_discrete_map=status_color_map, log_x=True, opacity=0.45,
  category_orders={'status_name': status_order},
  labels={'speaker_count': 'Speakers (log scale)', 'status_name': 'Status'},
  title=f'Speakers and Status (Spearman rho={q3_spearman.statistic:.2f})',
)
q3_box = px.box(
  q3_positive_speakers, x='status_name', y='speaker_count',
  color='status_name', color_discrete_map=status_color_map, log_y=True,
  category_orders={'status_name': status_order}, points=False,
  labels={'speaker_count': 'Speakers (log scale)', 'status_name': 'Status'},
  title='Speaker Counts by Status',
)
q3_correlation_display = html.Div([
  html.Span('Spearman rho', style={'color': '#52605a', 'fontSize': '16px'}),
  html.Strong(f'{q3_spearman.statistic:.3f}', style={'color': '#147d64', 'fontSize': '36px'}),
  html.Span(f'n = {len(q3_positive_speakers):,}', style={'color': '#52605a', 'fontSize': '14px'}),
], id='q3-correlation-display', style={
  'display': 'flex',
  'alignItems': 'baseline',
  'gap': '16px',
  'width': 'fit-content',
  'padding': '16px 22px',
  'margin': '12px 0',
  'backgroundColor': '#ffffff',
  'borderLeft': '4px solid #147d64',
  'borderRadius': '4px',
})

q4_isolate = px.bar(
  isolate_summary, x='group_name', y='non_safe_rate',
  text='language_count',
  labels={'group_name': 'Language group', 'non_safe_rate': 'Non-safe share'},
  title='Non-Safe Share: Isolates and Languages with a Family',
)
q4_family_size = px.bar(
  family_summary, x='family_group', y='non_safe_rate', text='language_count',
  category_orders={'family_group': family_group_order},
  labels={'family_group': 'Family size (languages)', 'non_safe_rate': 'Non-safe share'},
  title='Non-Safe Share by Family Size',
)

q6_spearman = scipy.stats.spearmanr(
  np.log10(df6['speaker_count']), df6['inventory_size'],
)
q6_scatter = px.scatter(
  df6, x='speaker_count', y='inventory_size', log_x=True,
  trendline='lowess', opacity=0.5,
  labels={'speaker_count': 'Speakers (log scale)', 'inventory_size': 'Phoneme inventory size'},
  title=f'Phoneme Inventory and Speakers (Spearman rho={q6_spearman.statistic:.2f})',
)
speaker_bins = pd.qcut(
  df6['speaker_count'], q=min(5, df6['speaker_count'].nunique()), duplicates='drop',
)
speaker_bin_order = speaker_bins.cat.categories.astype(str).tolist()
df6['speaker_bin'] = speaker_bins.astype(str)
q6_box = px.box(
  df6, x='speaker_bin', y='inventory_size', points=False,
  category_orders={'speaker_bin': speaker_bin_order},
  labels={'speaker_bin': 'Speaker-count quantile', 'inventory_size': 'Phoneme inventory size'},
  title='Inventory Size Across Speaker-Count Groups',
)

q7_heatmap = px.imshow(
  q7_correlation.loc[
    ['mean_status', 'non_safe_ratio'],
    ['gdp_pc', 'population', 'pop_density', 'net_migration', 'literacy_rate', 'phones_per_k'],
  ],
  color_continuous_scale='RdBu', zmin=-1, zmax=1,
  text_auto=True, title='Country Factors and Mean Endangerment Status (Spearman)',
)
q7_heatmap.update_layout(height=760, autosize=True)

# most of this q8 code is disgusting, and for that I am deeply remorseful
if len(q8_eligible_ids) >= 2 and not q8_train_df.empty:
  q8_features = ['family', 'region_name', 'latitude', 'longitude']
  q8_target = q8_train_df['status_id']
  q8_test_size = min(0.5, max(0.25, len(q8_eligible_ids) / len(q8_target) + 0.02))
  q8_x_train, q8_x_test, q8_y_train, q8_y_test = train_test_split(
    q8_train_df[q8_features], 
    q8_target,
    test_size=q8_test_size, 
    random_state=42, 
    stratify=q8_target,
  )
  q8_preprocessor = ColumnTransformer([
    ('categories', Pipeline([
      ('imputer', SimpleImputer(strategy='most_frequent')),
      ('one_hot', OneHotEncoder(handle_unknown='ignore')),
    ]), ['family', 'region_name']),
    ('coordinates', Pipeline([
      ('imputer', SimpleImputer(strategy='median')),
      ('scale', StandardScaler()),
    ]), ['latitude', 'longitude']),
  ])
  q8_model = Pipeline([
    ('preprocessor', q8_preprocessor),
    ('classifier', LogisticRegression(max_iter=1000, class_weight='balanced')),
  ])
  q8_model.fit(q8_x_train, q8_y_train)
  q8_predictions = q8_model.predict(q8_x_test)
  q8_labels = sorted(q8_eligible_ids)
  q8_confusion = confusion_matrix(q8_y_test, q8_predictions, labels=q8_labels)
  q8_label_names = [status_name_by_id[status_id] for status_id in q8_labels]
  q8_confusion_figure = px.imshow(
    q8_confusion, 
    x=q8_label_names, 
    y=q8_label_names, 
    text_auto=True,
    color_continuous_scale='Blues', 
    aspect='auto',
    labels={
      'x': 'Predicted status', 
      'y': 'Actual status', 
      'color': 'Languages'
    },
    title='Status Classification',
  )
  q8_metrics = pd.DataFrame({
    'Metric': ['Accuracy'],
    'Score': [
      accuracy_score(q8_y_test, q8_predictions),
    ],
  })
  q8_metrics_figure = px.bar(
    q8_metrics, 
    x='Metric', 
    y='Score', 
    text_auto=True, 
    range_y=[0, 1],
    title='Model Scores',
  )
else:
  q8_confusion_figure = go.Figure().add_annotation(
    text='Not enough examples per status for a stratified train/test split.',
    showarrow=False,
  )
  q8_metrics_figure = go.Figure().add_annotation(
    text='Model scores unavailable for this dataset.', showarrow=False,
  )

app = Dash()

def make_region_figures(mode):
  values = df2 if mode == 'count' else df2_2
  metric_name = 'Language count' if mode == 'count' else 'Languages (%)'
  title_suffix = 'Count' if mode == 'count' else 'Percent of Region'
  heatmap = px.imshow(
    values, 
    color_continuous_scale='YlGnBu', 
    aspect='auto',
    labels={'x': 'Status', 'y': 'Region', 'color': metric_name},
    title=f'Regional Status Distribution ({title_suffix})',
  )
  long_values = values.rename_axis('region_name').reset_index().melt(
    id_vars='region_name', 
    var_name='status_name', 
    value_name='value',
  )
  stacked = px.bar(
    long_values, 
    x='value', 
    y='region_name', 
    color='status_name',
    color_discrete_map=status_color_map, 
    barmode='stack', 
    orientation='h',
    category_orders={'status_name': status_order},
    labels={'value': metric_name, 'region_name': 'Region', 'status_name': 'Status'},
    title=f'Regional Status Totals ({title_suffix})',
  )
  return heatmap, stacked

@app.callback(
  Output('q2-heatmap', 'figure'),
  Output('q2-stacked', 'figure'),
  Input('q2-mode', 'value'),
)
def update_region_figures(mode):
  return make_region_figures(mode)

initial_q2_figures = make_region_figures('count')
q2_sunburst = px.sunburst(
  region_status_long, 
  path=['region_name', 'status_name'], 
  values='language_count',
  color='status_name', 
  color_discrete_map=status_color_map,
  title='Language Counts by Region and Status',
)
q2_sunburst.update_layout(height=760, autosize=True)

section_style = {
  'padding': '32px clamp(18px, 5vw, 72px)',
  'borderBottom': '1px solid #d5ddd5',
}
heading_style = {'color': '#1b302b', 'marginBottom': '8px'}
description_style = {'color': '#52605a', 'maxWidth': '900px', 'lineHeight': '1.55'}
graph_style = {'backgroundColor': '#fff', 'borderRadius': '6px'}


# build the layout
app.layout = html.Main([
  html.Section([
    html.H1('World Languages: Endangerment Report', style=heading_style),
    html.P('Language locations and recorded endangerment status.', style=description_style),
    dcc.Graph(
      id='map-graph', 
      figure=map, 
      style=graph_style
    ),
  ], style=section_style),
  html.Section([
    html.H2('1. Which Countries Have the Highest Endangerment?', style=heading_style),
    html.P('Countries include at least five languages with known, non-extinct status. The share counts vulnerable through moribund languages as non-safe.', style=description_style),
    dcc.Graph(
      id='q1-choropleth', 
      figure=q1_choropleth, 
      style=graph_style),
    dcc.Graph(
      id='q1-country-ranking', 
      figure=q1_bar, 
      style=graph_style),
  ], style=section_style),
  html.Section([
    html.H2('2. How Does Status Vary by Region?', style=heading_style),
    html.P('Counts include every status category in the database, including unknown and extinct.', style=description_style),
    dcc.RadioItems(
      id='q2-mode',
      options=[{'label': 'Count', 'value': 'count'}, {'label': 'Percent', 'value': 'percent'}],
      value='count', 
      inline=True,
    ),
    dcc.Graph(
      id='q2-heatmap', 
      figure=initial_q2_figures[0], 
      style=graph_style
    ),
    dcc.Graph(
      id='q2-stacked', 
      figure=initial_q2_figures[1], 
      style=graph_style
    ),
    dcc.Graph(
      id='q2-sunburst', 
      figure=q2_sunburst, 
      style=graph_style
    ),
  ], style=section_style),
  html.Section([
    html.H2('3. Are Speaker Counts Associated with Endangerment?', style=heading_style),
    html.P('Unknown status remains in the plots; languages without speaker counts and non-positive counts are omitted from log-scale views.', style=description_style),
    q3_correlation_display,
    dcc.Graph(
      id='q3-speaker-scatter', 
      figure=q3_scatter, 
      style=graph_style
    ),
    dcc.Graph(
      id='q3-speaker-box', 
      figure=q3_box, 
      style=graph_style
    ),
  ], style=section_style),
  html.Section([
    html.H2('4. Are Isolates More Often Non-Safe?', style=heading_style),
    html.P('Rates exclude unknown and extinct statuses. Family-size groups count languages sharing the same family identifier.', style=description_style),
    dcc.Graph(
      id='q4-isolate-rate', 
      figure=q4_isolate, 
      style=graph_style
    ),
    dcc.Graph(
      id='q4-family-size', 
      figure=q4_family_size, 
      style=graph_style
    ),
  ], style=section_style),
  html.Section([
    html.H2('5. Where Are Languages Located?', style=heading_style),
    html.P('The histogram uses five-degree latitude bins; the geographic view includes languages with recorded coordinates.', style=description_style),
    dcc.Graph(
      id='latitude-histogram-chart', 
      figure=fig, 
      style=graph_style
    ),
    dcc.Graph(
      id='q5-geographic-scatter', 
      figure=q5_geo, 
      style=graph_style
    ),
  ], style=section_style),
  html.Section([
    html.H2('6. Which Country Factors Track with Endangerment?', style=heading_style),
    html.P('Status outcomes are aggregated to one row per country before Spearman correlation with country indicators.', style=description_style),
    dcc.Graph(
      id='q7-country-correlation', 
      figure=q7_heatmap, 
      style=graph_style
    ),
  ], style=section_style),
  html.Section([
    html.H2('7. Can Status Be Predicted from Family, Region, and Coordinates?', style=heading_style),
    dcc.Graph(
      id='q8-confusion-matrix', 
      figure=q8_confusion_figure, 
      style=graph_style
    ),
    dcc.Graph(
      id='q8-model-metrics', 
      figure=q8_metrics_figure,
      style=graph_style
    ),
  ], style=section_style),
  html.Section([
    html.H2('Citations', style=heading_style),
    html.H3('Data', style=heading_style),
    html.P('1. Glottolog CLDF Hammarström, H., Forkel, R., Haspelmath, M., & Bank, S. (2026). Glottolog (Version 5.3) [Data set]. Max Planck Institute for Evolutionary Anthropology. https://glottolog.org'),
    html.P('2. World Languages, Steuber, L. (2026). World languages: 7,130 languages with coordinates and features [Data set]. Hugging Face. https://doi.org/10.5281/zenodo.18320704'),
    html.P('3. PHOIBLE Moran, S., & McCloy, D. (Eds.). (2019). PHOIBLE 2.0 [Data set]. Max Planck Institute for the Science of Human History. https://doi.org/10.5281/zenodo.2626687'),
    html.P('4. bnokoro. (n.d.). Countries of the world [Data set]. GitHub. https://github.com/bnokoro/Data-Science/blob/master/countries%20of%20the%20world.csv'),
    html.P('5. dr5hn. (n.d.). Countries-states-cities-database: countries.csv [Data set]. GitHub. https://github.com/dr5hn/countries-states-cities-database/blob/master/csv/countries.csv'),
    html.Br(),
    html.H3('Technologies', style=heading_style),
    html.P('1. PySpark: Zaharia, M., Xin, R. S., Wendell, P., Das, T., Armbrust, M., Dave, A., Meng, X., Rosen, J., Venkataraman, S., Franklin, M. J., Ghodsi, A., Gonzalez, J., Shenker, S., & Stoica, I. (2016). Apache Spark: A unified engine for big data processing. Communications of the ACM, 59(11), 56–65. https://doi.org/10.1145/2934664'),
    html.P('2. Airflow: Apache Software Foundation. (n.d.). Apache Airflow [Computer software]. https://airflow.apache.org'),
    html.P('3. Plotly+Dash: Plotly Technologies Inc. (n.d.). Dash [Computer software]. https://github.com/plotly/dash'),
    html.P('4. Pandas: The pandas development team. (n.d.). pandas-dev/pandas: Pandas [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.3509134'),
    html.P('5. Postgres: PostgreSQL Global Development Group. (2024). PostgreSQL (Version 18.6) [Computer software]. https://www.postgresql.org/'),
  ], style=section_style)
], style={
  'fontFamily': 'Georgia, serif', 
  'backgroundColor': '#f3f5f1', 
  'color': '#1b302b', 
  'margin': '0 auto', 
  'maxWidth': '1440px'
})


if __name__ == '__main__':
  app.run(debug=True)