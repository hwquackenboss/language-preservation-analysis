# Summary
### General Steps
[x] finish writing this plan
[x] set up git properly
[ ] write a normalized postreSQL schema
[ ] pick 7 or 8 questions/hypotheses to test
[ ] get a clean ETL working in Pandas
[ ] transfer ETL process to PySpark
[ ] DAGify PySpark ETL with Airflow
[ ] build Dash app that illustrates hypothesis tests
[ ] (stretch) deploy dash app
[ ] 
 
### Data Sources
1. Glottolog
2. WALS
3. Grambank
4. PHOIBLE
5. Steuber(HuggingFace)

# Database
### Relational Tables
1. data_source: provenance for each dataset
2. language: general nexus table for language-level languoids, build from Glottolog first
3. languoid: all langoids (languages, dialects, language families, pidgins, pseudolanguages), from Glottolog
4. country: all countries, include any relevant economic, social, ethnic data as well
5. feature: typological features via Grambank and WALS
6. feature_value: mappings of features to their allowed values
7. language_feature: pairs languages with their features
8. phoneme: list of phonemes
9. phoneme_language: bridge between phonemes and languages

### Lookup Tables
1. macroarea: id, macroarea_name
2. endangerment: id, endangerment_status

### Other
1. rejected_rows

### ERD


# Questions/Hypotheses

### Misc
aes-not_endangered,aes,not endangered,EGIDS: <=6a; UNESCO: safe; ElCat: safe,1
aes-threatened,aes,threatened,EGIDS: 6b; UNESCO: vulnerable; ElCat: vulnerable,2
aes-shifting,aes,shifting,EGIDS: 7; UNESCO: definitely endangered; ElCat: definitely endangered,3
aes-moribund,aes,moribund,EGIDS: 8a; UNESCO: severely endangered; ElCat: severely endangered,4
aes-nearly_extinct,aes,nearly extinct,EGIDS: 8b; UNESCO: critically endangered; ElCat: critically endangered,5
aes-extinct,aes,extinct,EGIDS: >=9; UNESCO: extinct; ElCat: extinct,6