import pandas as pd
import os
import reverse_geocode
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.sdk import dag, task

os.chdir(os.path.dirname(__file__))

@dag(schedule=None, catchup=False, tags=['capstone'])
def data_exploration_dag():
  # geolocator helper
  def get_country(lat, lon): 
    if pd.isna(lat) or pd.isna(lon):
      return None
    else:
      return reverse_geocode.search([(lat, lon)])[0]['country_code']
    

  # loading into dataframes
  glottolog_df = pd.read_csv('./datasets/languages/glottolog_languages.csv')
  glottolog2_df = pd.read_csv('./datasets/languages/glottolog_languages_2.csv')
  values_df = pd.read_csv('./datasets/languages/glottolog_values.csv')
  steuber_df = pd.read_json('./datasets/languages/steuber_languages.json')


  # cleaning up the steuber dataframe
  steuber_gl_df = steuber_df['glottolog'].apply(pd.Series)
  steuber_df = steuber_df.drop(columns=['glottolog']).join(steuber_gl_df, how='left')
  steuber_df = steuber_df[[
    'glottocode', 
    'macroarea', 
    'speaker_count'
  ]]
  steuber_sc_dl = steuber_df['speaker_count'].apply(pd.Series)
  steuber_df = steuber_df.drop(columns=['speaker_count']).join(steuber_sc_dl, how='left')
  steuber_df = steuber_df[[
    'glottocode', 
    'macroarea', 
    'count'
  ]]

  # cleaning up the glottolog dataframe
  glottolog_df = glottolog_df[glottolog_df['level'] == 'language']
  glottolog_df = glottolog_df[['name', 'id', 'iso639P3code', 'parent_id']]
  # glottolog_df = glottolog_df[~glottolog_df['name'].str.contains('Unclassifi')]

  # cleaning up the second glottolog dataframe
  glottolog2_df = glottolog2_df[[
    'ID', 
    'Closest_ISO369P3code',
    'Latitude',
    'Longitude'
  ]].rename(columns={
    'Closest_ISO369P3code': 'iso_suppl',
    'Latitude': 'latitude',
    'Longitude': 'longitude'
  })
  glottolog2_df['country'] = glottolog2_df.apply(
    lambda row: get_country(
      row['latitude'], 
      row['longitude']
    ), axis=1
  )
  glottolog2_df['country'] = glottolog2_df['country'].str.split(',').str[0]

  # cleaning up the values dataframe
  values_df = values_df[values_df['Parameter_ID'] == 'aes']
  values_df = values_df[[
    'Language_ID',
    'Value'
  ]].rename(columns={
    'Language_ID': 'glottocode',
    'Value': 'endangerment'
  })

  # merging the dataframes
  merged_df = pd.merge(
    glottolog_df, 
    steuber_df, 
    how='left', 
    left_on=['id'], 
    right_on=['glottocode']
  )
  merged_df = pd.merge(
    merged_df, 
    glottolog2_df, 
    how='left', 
    left_on=['id'], 
    right_on=['ID']
  )
  merged_df = pd.merge(
    merged_df, 
    values_df, 
    how='left', 
    left_on=['id'], 
    right_on=['glottocode']
  )
  merged_df['iso639P3code'] = merged_df['iso639P3code'].fillna(merged_df['iso_suppl'])
  merged_df['endangerment'] = merged_df['endangerment'].fillna(0)
  merged_df['country'] = merged_df['country'].fillna(merged_df['macroarea'])

  # trimming down the final df
  df = merged_df[[
    'name', 
    'id', 
    'iso639P3code', 
    'country', 
    'count', 
    'endangerment', 
    'parent_id'
  ]]
  df.rename(columns={
    'id': 'glottocode', 
    'iso639P3code': 'iso', 
    'count': 'speaker_count'
  }, inplace=True)

  df.to_csv('output/test.csv', index=False)

  print(df)

data_exploration_dag()