import os
from typing import Literal

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, split, explode, trim, udf, when
from pyspark.sql.types import StringType
# import reverse_geocode

spark = SparkSession.builder.getOrCreate()


jdbc_options = {
  "url": os.environ["spark.postgres.language.url"],
  "user": os.environ["spark.postgres.language.user"],
  "password": os.environ["spark.postgres.language.password"],
  "driver": "org.postgresql.Driver",
}


# def get_country(lat, lon): 
#   if lat.isna() or lon.isna():
#     return None
#   else:
#     return reverse_geocode.search([(lat, lon)])[0]['country_code']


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

# base datasets
dr5hn_df = extract('dr5hn_countries', 'csv')
bnokoro_df = extract('bnokoro_countries', 'csv')
status_df = extract('endangerments', 'csv')
glottolog1_df = extract('glottolog_languages', 'csv')
glottolog2_df = extract('glottolog_languages_2', 'csv')
gl_values_df = extract('glottolog_values', 'csv')
steuber_raw_df = extract('steuber_languages', 'json')
phoible_df = extract('phoible', 'parquet')


# region ETL
region_df = dr5hn_df.select('subregion_id', 'subregion').distinct()
region_df = region_df.withColumnRenamed('subregion', 'region_name')
region_df = region_df.withColumnRenamed('subregion_id', 'region_id')
region_df = region_df.dropna(how='any', thresh=None, subset=None)
load(region_df, 'region')


# country ETL
subregion_df = dr5hn_df.select('iso2', 'subregion_id')
subregion_df = subregion_df.withColumnsRenamed({
  'iso2': 'country_id',
  'subregion_id': 'region_id'
})
bnokoro_trimmed_df = bnokoro_df.select(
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


# status ETL
load(status_df, "status")


# languoid ETL
glottolog1_trimmed_df = glottolog1_df.select(
  col('id')                   .alias('languoid_id'),
  col('name')                 .alias('languoid_name'),
  col('level'),
  col('parent_id')            .alias('parent')
)
glottolog2_trimmed_df = glottolog2_df.select(
  col('glottocode')           .alias('languoid_id'),
  col('Closest_ISO369P3code') .alias('iso'),
  col('Latitude')             .alias('latitude'),
  col('Longitude')            .alias('longitude')
)
languoid_df = glottolog1_trimmed_df.join(glottolog2_trimmed_df, on='languoid_id', how='left')
load(languoid_df, "languoid")

# language ETL
leveled_df = glottolog1_df.select(
  col('id')                   .alias('language_id'),
  col('name')                 .alias('language_name'),
  col('family_id')            .alias('family')
).filter(glottolog1_df.level == 'language')

steuber_df = steuber_raw_df.select(
    col('glottolog.glottocode') .alias('language_id'),
    col('speaker_count.count')  .alias('speaker_count')
  )

endangerment_df = (
  gl_values_df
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


# language_country
glot2_df = glottolog2_df.filter(col('level') == 'language')
glot2_df = glot2_df.select(
  col('ID')         .alias('language_id'), 
  col('Countries'),
  col('Latitude')   .alias('latitude'),
  col('Longitude')  .alias('longitude')
)

# get_country_udf = udf(get_country, StringType())

# country_from_coords = get_country_udf(col("latitude"), col("longitude"))

# glot2_df = glot2_df.withColumn(
#   "Countries",
#   when(
#     col("Countries").isNull() | (trim(col("Countries")) == ""),
#      country_from_coords
#   ).otherwise(col("Countries"))
# )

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


# phoneme ETL
phoneme_df = (
  phoible_df
  .select(
    col('phoneme').alias('symbol'),
    col('segment_class').alias('class')
  )
)

load(phoneme_df, 'phoneme')