# Summary
### Overview
In this project I'm going to be making a big database of world languages and all relevant tables that relate to them including dialects/families, countries, phonological features, etc. There is plenty of quantifiable data to choose from. I will be testing a number of hypotheses especially relating to language endangerment, and using the cleaned and normalized data to perform statistical analysis and create visualization to resolve my hypotheses.

### General Steps
[x] finish writing this plan - day 1
[x] set up git properly - day 1
[x] pandas exploration - day 1
[x] write a normalized postreSQL schema - day 2
[x] pick 7 or 8 questions/hypotheses to test - day 2
[x] get docker and docker compose set up - day 2
[x] get airflow working with data_exploration - day 2
[x] get airflow hooked up to pyspark - day 3
[x] DAGify schema - day 3
[x] write ETL in PySpark - day 3-4
[x] add functions and classes to ETL - day 4
[x] DAGify PySpark ETL with Airflow - day 4
[x] get vertical slice up to Dash with table and map graphic - day 5
[x] identify statistical tools needed to quantitatively test hypotheses - day 5
[x] write logic to do statistical analysis for relevant questions - day 6
[x] build Dash app that illustrates hypothesis tests - day 7
[x] create powerpoint, hook everything up and prepare for presentation - day 7
[ ] clean up ERD - day 8
[ ] finish README setup instructions - day 8
[ ] clean everything up - day 9
[ ] overflow - day 10-14

### Data Sources (see README)
1. Glottolog
4. PHOIBLE
5. Steuber(HuggingFace)
6. bnokoro
7. dr5hn

# Database
### Relational Tables
1. data_source: provenance for each dataset
2. language: general nexus table for language-level languoids, build from Glottolog first
3. languoid: all langoids (languages, dialects, language families, pidgins, pseudolanguages), from Glottolog
4. country: all countries, include any relevant economic, social, ethnic data as well
5. feature: typological features via WALS
6. feature_value: mappings of features to their allowed values
7. language_feature: pairs languages with their features
8. phoneme: list of phonemes
9. phoneme_language: bridge between phonemes and languages

### Lookup Tables
1. region: id, region_name
2. endangerment: id, endangerment_status

### ERD
![alt text](erd.png)


# Questions/Hypotheses
1. which countries have the highest ratio of endangered languages (mean of all language endangerment statuses and/or ratio of safe and non-safe languages for countries with more than X languages)
2. which regions contain the highest concentration of total non-safe, vulnerable, endangered, severely endangered, critically endangered, and extinct languages (total count and percent of total)
3. how strong is the correlation between number of speakers and endangerment status? (correlation matrix and scatter plot)
4. do language isolates (possibly including microfamilies) have a higher rate of endangerment?
5. does language density (languages per country, or concentration of latitudes) increase closer to the equator?
6. does inventory size correlate with speaker population?
7. what country factors correlate most strongly with endangerment status?
8. can endangerment status be predicted from family, region, or lat/lon?

# Visualizaton Planning
### 1
DATA:
  language_country > language > status (grouped by country)
  SQL aggregate count, avg(endangerment_id), filter (where endangerment_id > safe_id) + minimum language threshold

VIS: choropleth
OF: non-safe ratio

VIS: bar chart
OF: top 15-20 countries

### 2
DATA:
  status < language < language_country > country > region

VIS: px.imshow/go.Heatmap
OF: regions x status (count/% toggle)

VIS: stacked bar chart
OF: regions x status (count/% toggle)

VIS: px.sunburst
OF: region -> amount of each status within

### 3
TOOL: pandas.DataFrame.corr()
TOOL: scipi.stats.spearmanr / kendalltau

VIS: px.imshow
OF: df.corr(method='spearman') + other country stats

VIS: scatterplot (log x, jittered y, color status)
OF: speakercount/endangerment status

VIS: box/violin plot
OF: log speakers per status category

BLURB: explain how unknown statuses and NULL speaker counts are handled

### 4
TOOL: possibly recursive CTE

VIS: grouped/stacked bar chart
OF: isolates/microfamilies/families

VIS: bar chart
OF: non-safe rate by family size bucket

### 5
DATA: languoid.latitude

VIS: histogram
OF: languages by latitude (5 degree bins?)

VIS: px.scatter_geo
OF: languages by lat and long

### 6
DATA: count(*) per language_id in phoneme_language joined to language.speaker_count

TOOL: SciPy spearman on log speakers

VIS: scatterplot log x + lowess trendline (req. statsmodels)
OF: inventory size / speaker pop

VIS: box plots
OF: inventory size by speaker count bins

### 7
DATA:
  language_country > language > status (grouped by country)
  SQL aggregate count, avg(endangerment_id), filter (where endangerment_id > safe_id) + minimum language threshold

VIS: correlation matrix
OF: non-safe ratio (or full status scale) / various country stats

### 8
TOOL: sklearn

DATA: all relevant data

MODEL: logistic regression
OF: tbd

# Slideshow Planning
### Slide 1 - Header
- title
- name/year
- graphic

### Slide 2 - Introduction
- explanation of data
- overview of project

### Slide 3 - Questions
- list of questions

### Slide 4 - Database
- dramatically oversimplified ERD diagram

### Slide 5 - Dashboard
- dashboard link
- dashboard screenshots

### Slide 6 - Conclusions
- list of conclusions
