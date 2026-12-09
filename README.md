# Questions/Hypotheses
1. which countries have the highest ratio of endangered languages (mean of all language endangerment statuses and/or ratio of safe and non-safe languages for countries with more than X languages)
2. which regions contain the highest concentration of total non-safe, vulnerable, endangered, severely endangered, critically endangered, and extinct languages (total count and percent of total)
3. how strong is the correlation between number of speakers and endangerment status? (correlation matrix and scatter plot)
4. do language isolates (possibly including microfamilies) have a higher rate of endangerment?
5. does language density (languages per country, or concentration of latitudes) increase closer to the equator?
6. what country factors correlate most strongly with endangerment status?
7. can endangerment status be predicted from family, region, or lat/lon?

# Citations
## APA
### Data
1. Glottolog CLDF Hammarström, H., Forkel, R., Haspelmath, M., & Bank, S. (2026). Glottolog (Version 5.3) [Data set]. Max Planck Institute for Evolutionary Anthropology. https://glottolog.org
2. World Languages, Steuber, L. (2026). World languages: 7,130 languages with coordinates and features [Data set]. Hugging Face. https://doi.org/10.5281/zenodo.18320704
4. PHOIBLE Moran, S., & McCloy, D. (Eds.). (2019). PHOIBLE 2.0 [Data set]. Max Planck Institute for the Science of Human History. https://doi.org/10.5281/zenodo.2626687
5. bnokoro. (n.d.). Countries of the world [Data set]. GitHub. https://github.com/bnokoro/Data-Science/blob/master/countries%20of%20the%20world.csv
6. dr5hn. (n.d.). Countries-states-cities-database: countries.csv [Data set]. GitHub. https://github.com/dr5hn/countries-states-cities-database/blob/master/csv/countries.csv

### Technologies
1. PySpark: Zaharia, M., Xin, R. S., Wendell, P., Das, T., Armbrust, M., Dave, A., Meng, X., Rosen, J., Venkataraman, S., Franklin, M. J., Ghodsi, A., Gonzalez, J., Shenker, S., & Stoica, I. (2016). Apache Spark: A unified engine for big data processing. Communications of the ACM, 59(11), 56–65. https://doi.org/10.1145/2934664
2. Airflow: Apache Software Foundation. (n.d.). Apache Airflow [Computer software]. https://airflow.apache.org
3. Plotly+Dash: Plotly Technologies Inc. (n.d.). Dash [Computer software]. https://github.com/plotly/dash
4. Pandas: The pandas development team. (n.d.). pandas-dev/pandas: Pandas [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.3509134
5. Postgres: PostgreSQL Global Development Group. (2024). PostgreSQL (Version 18.6) [Computer software]. https://www.postgresql.org/

## Data Sources
Glottolog: https://github.com/glottolog/glottolog-cldf
  - glottolog_languages.csv
  - glottolog_languages_2.csv
  - glottolog_values.csv

Steuber: https://huggingface.co/datasets/lukeslp/world-languages
  - steuber_languages.json

PHOIBLE: https://github.com/phoible/dev
  - phonemes.parquete

Blessing Okoro: https://github.com/bnokoro/Data-Science/blob/master/countries%20of%20the%20world.csv
  - bnokoro_countries.csv

Darshan Gada: https://github.com/dr5hn/countries-states-cities-database/blob/master/csv/countries.csv
  - dr5hn_countries.csv

compiled myself
  - endangerments.csv
  - source.csv

## Technologies
- Python
- Docker
- Apache Airflow
- Apache Spark
- PySpark
- PostgreSQL
- Pandas
- Plotly
- Plotly Dash

# ETL DAG Explanation
The first half of this project involves running extracting, transforming, and loading raw data into a normalized database for later use. The ETL logic itself runs entirely in Airflow and Spark containers with Docker.
### Docker Composition
This project's docker-compose.yml specifies three distinct services:
1. leader: the Spark leader, which delegates the main ETL process to the worker service
2. worker: the Spark worker, which executes the main ETL process
3. af: the Airflow container, which orchestrates the Spark ETL run
### DAG Organization
The project's main DAG has two tasks. First, it applies the database schema to the Postgres database, ensuring adjustments needed to the schema are applied regularly. The second task is the ETL execution itself, which runs the  ETL file as a whole. 
### Data Ingestion
Within the jobs/etl.py file, an extract() function delegates data file extraction to one of three file format extract functions based on the file format that the data comes in, and each uses PySpark to bring the raw data into memory as dataframes.
### Spark/PySpark Transformation
Transforming and loading are ultimately run within the same function. The functions use PySpark transformation methods to work the data into the right shape to fit in the database, as well as sorting out invalid and duplicate data.
### Loading Logic
Since the loading logic is the same between all tables, a simple load function is included at the end of each table's ETL function, which appends the data to the database, with JDBC enabling this to be done from the containers when the ETL job runs.

# Machine Learning
The last question's analysis in this project relies on a linear regression machine learning model to make predictions about the conservation status of a language based on four factors: language family, geographic region, and it's latitude/longitude coordinates. A preprocessing function imputes missing data in categorical columns, and a SKLearn OneHotEncoder converts region categories into binary columns so that the model can train on the provided metrics. Then a linear regression model is built using the preprocessed data, fitted, and worked into a confusion matrix, and a single-item bar chart that provides a visualization for the accuracy rate.

Please note: the names of the dataframes used for questions 6 and 7 appear as 7 and 8, due to one question ultimately being cut due to time and incomplete data.

# Conclusions
Q1 & Q2: There is a significantly higher concentration of non-safe languages in the ‘New World’.
Q3: Speaker count and endangerment status correlate moderately, but very large languages can be endangered, while very small languages can be robust.
Q4: The more related languages a language has, the more likely it is to be safe from endangerment.
Q5: Adjusting for amount of land at each latitude, language concentration by area correlates to proximity to the equator.
Q6: There does not appear to be any good correlations between contemporary country factors and language endangerment.
Q7: Given limited information, it is possible to predict with moderate success the endangerment status of a language.

# Running Instructions
### Installing Postgres (if not already installed)
Follow these instructions to set up a local Postgres instance: https://www.postgresql.org/docs/current/tutorial-install.html
### Setting up .env
Copy example.env or just remove 'example' from the file name in order to get a file called '.env', and fill out your Postgres credentials, and your desired Airflow credentials.
### Unzipping Datasets
Extract the data.zip file into the datasets/ directory under the project root directory such that the individual files are all under the datasets/ directory.
### Set Up Docker Desktop
Follow these instructions to set up Docker Desktop if it is not done already: https://docs.docker.com/desktop/setup/install/
### Create the Containers
With a terminal in the project directory, enter `docker compose up -d`. This will create and start the Airflow and 
### Connect to Airflow
In a browser, navigate to http://localhost:8080, and if everything is running correctly, the airflow authentication screen should appear. Enter your chosen username and password from the .env file.
### Run the ETL DAG
Click the 'Dags' tab, and run the 'execute' dag with the triangle button. This will first rebuild the database schema, and then perform the ETL operations
### View the Dash report
To view the report, enter `python dashboard.py` in the terminal at the project directory and wait for it to start up. After it has, access the report at http://localhost:8050