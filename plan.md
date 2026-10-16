# Summary
### Overview
In this project I'm going to be making a big database of world languages and all relevant tables that relate to them including dialects/families, countries, phonological features, etc. There is plenty of quantifiable data to choose from. I have not yet picked out my hypotheses but I plan to do that after I have the data in some kind of cleaned up form when I can determine what will be viable to test.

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
[ ] identify statistical tools needed to quantitatively test hypotheses - day 5
[ ] write logic to do statistical analysis for relevant questions - day 5
[ ] build Dash app that illustrates hypothesis tests - day 6
[ ] create powerpoint, hook everything up and prepare for presentation - day 6-7
[ ] (stretch) live-deploy dash app - day 7
[ ] (stretch) do machine learning for question 7
[ ] overflow - day 9-10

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
7. can endangerment status be predicted from family, macroarea, or location?
8. (I swear I had another, maybe it will come back to me)

### Pastebin
