import os
from typing import Literal

from pyspark.sql import SparkSession, Window # type: ignore
from pyspark.sql.functions import col, split, explode, row_number # type: ignore
from pyspark.sql.types import StringType # type: ignore

spark = SparkSession.builder.getOrCreate()


jdbc_options = {
  "url": os.environ["postgres.url"],
  "user": os.environ["postgres.user"],
  "password": os.environ["postgres.password"],
  "driver": "org.postgresql.Driver",
}


def extract_parquet(data_name):
  return (
    spark
    .read
    .parquet(f'/opt/spark/files/in/{data_name}.parquet')
  )


def extract_json(data_name):
  return (
    spark
    .read
    .option("multiLine", True)
    .json(f'/opt/spark/files/in/{data_name}.json')
  )


def extract_csv(data_name):
  return (
    spark
    .read
    .csv(f'/opt/spark/files/in/{data_name}.csv', 
      header=True, 
      inferSchema=True
    )
  )


def extract(data_name: str, format: Literal['csv', 'json', 'parquet']):
  if format == 'csv':
    return extract_csv(data_name)
  elif format == 'json':
    return extract_json(data_name)
  elif format == 'parquet':
    return extract_parquet(data_name)
  raise ValueError(f'Unsupported format: {format}')


def load(df, table: str):
  (df
  .write
  .format('jdbc')
  .options(**jdbc_options, dbtable=f'language.{table}')
  .mode('append')
  .save()
  )


def region_etl(df):
  region_df = df.select('subregion_id', 'subregion').distinct()
  region_df = region_df.withColumnRenamed('subregion', 'region_name')
  region_df = region_df.withColumnRenamed('subregion_id', 'region_id')
  region_df = region_df.dropna(how='any', thresh=None, subset=None)
  load(region_df, 'region')


def country_etl(df1, df2):
  subregion_df = df1.select('iso2', 'subregion_id')
  subregion_df = subregion_df.withColumnsRenamed({
    'iso2': 'country_id',
    'subregion_id': 'region_id'
  })
  bnokoro_trimmed_df = df2.select(
    col('ISO2')                         .alias('country_id'), 
    col('Country')                      .alias('country_name'), 
    col('GDP ($ per capita)')           .alias('gdp_pc'), 
    col('Population')                   .alias('population'), 
    col('`Pop. Density (per sq. mi.)`') .alias('pop_density'),
    col('Net migration')                .alias('net_migration'), 
    col('Literacy (%)')                 .alias('literacy_rate'), 
    col('Phones (per 1000)')            .alias('phones_per_k')
  )
  country_df = bnokoro_trimmed_df.join(
    subregion_df, 
    on='country_id', 
    how='outer'
  )
  load(country_df, "country")


def status_etl(df):
  load(df, "status")


def languoid_etl(df1, df2):
  glottolog1_trimmed_df = df1.select(
    col('id')                   .alias('languoid_id'),
    col('name')                 .alias('languoid_name'),
    col('level'),
    col('parent_id')            .alias('parent')
  )
  glottolog2_trimmed_df = df2.select(
    col('glottocode')           .alias('languoid_id'),
    col('Closest_ISO369P3code') .alias('iso'),
    col('Latitude')             .alias('latitude'),
    col('Longitude')            .alias('longitude')
  )
  languoid_df = glottolog1_trimmed_df.join(glottolog2_trimmed_df, on='languoid_id', how='left')
  load(languoid_df, "languoid")

def language_etl(df1, df2, df3):
  leveled_df = df1.select(
    col('id')                   .alias('language_id'),
    col('name')                 .alias('language_name'),
    col('family_id')            .alias('family')
  ).filter(glottolog1_df.level == 'language')

  steuber_df = df2.select(
      col('glottolog.glottocode') .alias('language_id'),
      col('speaker_count.count')  .alias('speaker_count')
  )
  
  endangerment_df = (
    df3
    .filter(gl_values_df.Parameter_ID == 'aes')
    .select(
      col('Language_ID')  .alias('language_id'),
      col('Value')        .alias('endangerment_id').cast('int')
    )
  )

  endangerment_df = endangerment_df.fillna(0, subset='endangerment_id')
  language_df = (
    leveled_df
    .join(steuber_df, on='language_id', how='left')
    .join(endangerment_df, on='language_id', how='left')
  )
  language_df = language_df.fillna(0, subset='endangerment_id')
  load(language_df, 'language')


def language_country_etl(df):
  glot2_df = df.filter(col('level') == 'language')
  glot2_df = glot2_df.select(
    col('ID')         .alias('language_id'), 
    col('Countries'),
    col('Latitude')   .alias('latitude'),
    col('Longitude')  .alias('longitude')
  )

  glot2_exploded_df = (
    glot2_df
    .withColumn('country_array', split(col('Countries'), ';'))
    .withColumn('country_id', explode(col('country_array')))
  )

  language_country_df = (
    glot2_exploded_df
    .select('language_id', 'country_id')
  )

  load(language_country_df, 'language_country')


def phoneme_etl(df):
  phoneme_df = (
    df
    .select(
        col('phoneme').alias('symbol'),
        col('segment_class').alias('class')
      )
    .distinct()
  )
  load(phoneme_df, 'phoneme')


def phoneme_language_etl(df):
  phoneme_language_source_df = (
    df
    .select(
      col('glottocode').alias('language_id'),
      col('phoneme').alias('symbol')
    )
    .distinct()
  )
  phoneme_lookup_df = (
    spark
    .read
    .format('jdbc')
    .options(**jdbc_options, dbtable='language.phoneme')
    .load()
    .select('phoneme_id', 'symbol')
  )
  language_lookup_df = (
    spark
    .read
    .format('jdbc')
    .options(**jdbc_options, dbtable='language.language')
    .load()
    .select('language_id')
  )
  phoneme_language_df = (
    phoneme_language_source_df
    .join(phoneme_lookup_df, on='symbol', how='inner')
    .join(language_lookup_df, on='language_id', how='inner')
    .select(
      col('phoneme_id'),
      col('language_id')
    )
    .distinct()
  )
  load(phoneme_language_df, 'phoneme_language')


def data_source_etl(df):
  load(df, 'data_source')



# running

dr5hn_df = extract('dr5hn_countries', 'csv')
bnokoro_df = extract('bnokoro_countries', 'csv')
status_df = extract('endangerments', 'csv')
glottolog1_df = extract('glottolog_languages', 'csv')
glottolog2_df = extract('glottolog_languages_2', 'csv')
gl_values_df = extract('glottolog_values', 'csv')
steuber_raw_df = extract('steuber_languages', 'json')
phoible_df = extract('phoible', 'parquet')
source_df = extract('source', 'csv')

region_etl(dr5hn_df)
country_etl(dr5hn_df, bnokoro_df)
status_etl(status_df)
languoid_etl(glottolog1_df, glottolog2_df)
language_etl(glottolog1_df, steuber_raw_df, gl_values_df)
language_country_etl(glottolog2_df)
phoneme_etl(phoible_df)
phoneme_language_etl(phoible_df)
data_source_etl(source_df)