import os

from pyspark.sql import SparkSession
from pyspark.sql.functions import col

spark = SparkSession.builder.getOrCreate()


jdbc_options = {
  "url": os.environ["spark.postgres.language.url"],
  "user": os.environ["spark.postgres.language.user"],
  "password": os.environ["spark.postgres.language.password"],
  "driver": "org.postgresql.Driver",
}


def load(df, table: str):
  df.write.format('jdbc').options(
    **jdbc_options,
    dbtable=f'language.{table}'
  ).mode('append').save()



# base datasets
dr5hn_df = spark.read.csv('/opt/spark/files/in/countries/dr5hn_countries.csv', header=True, inferSchema=True)
bnokoro_df = spark.read.csv('/opt/spark/files/in/countries/bnokoro_countries.csv', header=True, inferSchema=True)
status_df = spark.read.csv('/opt/spark/files/in/endangerments/endangerments.csv', header=True, inferSchema=True)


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
trimmed_bnokoro_df = bnokoro_df.select(
  'ISO2', 
  'Country', 
  'GDP ($ per capita)', 
  'Population', 
  col('`Pop. Density (per sq. mi.)`'),
  'Net migration', 
  'Literacy (%)', 
  'Phones (per 1000)'
)
trimmed_bnokoro_df = trimmed_bnokoro_df.withColumnsRenamed({
  'ISO2': 'country_id',
  'Country': 'country_name',
  'GDP ($ per capita)': 'gdp_pc',
  'Population': 'population',
  'Pop. Density (per sq. mi.)': 'pop_density',
  'Net migration': 'net_migration',
  'Literacy (%)': 'literacy_rate',
  'Phones (per 1000)': 'phones_per_k'
})
country_df = trimmed_bnokoro_df.join(subregion_df, on='country_id', how='left')
load(country_df, "country")


# status ETL
load(status_df, "status")


