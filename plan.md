# Summary
### Overview
In this project I'm going to be making a big database of world languages and all relevant tables that relate to them including dialects/families, countries, phonological features, etc. There is plenty of quantifiable data to choose from. I have not yet picked out my hypotheses but I plan to do that after I have the data in some kind of cleaned up form when I can determine what will be viable to test.

### General Steps
[x] finish writing this plan
[x] set up git properly
[x] write a normalized postreSQL schema
[ ] pick 7 or 8 questions/hypotheses to test
[ ] get a clean ETL working in Pandas
[ ] transfer ETL process to PySpark
[ ] DAGify PySpark ETL with Airflow
[ ] identify statistical tools needed to quantitatively test hypotheses
[ ] build Dash app that illustrates hypothesis tests
[ ] (stretch) live-deploy dash app
[ ] (stretch) pull more country metrics for more in-depth analysis
[ ] (stretch) add conlang data not included in Glottolog

### Data Sources (see README)
1. Glottolog
2. WALS
4. PHOIBLE
5. Steuber(HuggingFace)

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

### Pastebin
aes-not_endangered,aes,not endangered,EGIDS: <=6a; UNESCO: safe; ElCat: safe,1
aes-threatened,aes,threatened,EGIDS: 6b; UNESCO: vulnerable; ElCat: vulnerable,2
aes-shifting,aes,shifting,EGIDS: 7; UNESCO: definitely endangered; ElCat: definitely endangered,3
aes-moribund,aes,moribund,EGIDS: 8a; UNESCO: severely endangered; ElCat: severely endangered,4
aes-nearly_extinct,aes,nearly extinct,EGIDS: 8b; UNESCO: critically endangered; ElCat: critically endangered,5
aes-extinct,aes,extinct,EGIDS: >=9; UNESCO: extinct; ElCat: extinct,6