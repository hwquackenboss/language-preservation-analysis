# Introduction

# Citations
### APA
#### Data
1. Glottolog CLDF Hammarström, H., Forkel, R., Haspelmath, M., & Bank, S. (2026). Glottolog (Version 5.3) [Data set]. Max Planck Institute for Evolutionary Anthropology. https://glottolog.org
2. World Languages, Steuber, L. (2026). World languages: 7,130 languages with coordinates and features [Data set]. Hugging Face. https://doi.org/10.5281/zenodo.18320704
4. PHOIBLE Moran, S., & McCloy, D. (Eds.). (2019). PHOIBLE 2.0 [Data set]. Max Planck Institute for the Science of Human History. https://doi.org/10.5281/zenodo.2626687
5. bnokoro. (n.d.). Countries of the world [Data set]. GitHub. https://github.com/bnokoro/Data-Science/blob/master/countries%20of%20the%20world.csv
6. dr5hn. (n.d.). Countries-states-cities-database: countries.csv [Data set]. GitHub. https://github.com/dr5hn/countries-states-cities-database/blob/master/csv/countries.csv

#### Technologies
1. PySpark: Zaharia, M., Xin, R. S., Wendell, P., Das, T., Armbrust, M., Dave, A., Meng, X., Rosen, J., Venkataraman, S., Franklin, M. J., Ghodsi, A., Gonzalez, J., Shenker, S., & Stoica, I. (2016). Apache Spark: A unified engine for big data processing. Communications of the ACM, 59(11), 56–65. https://doi.org/10.1145/2934664
2. Snowflake: Dageville, B., Cruanes, T., Zukowski, M., Antonov, V., Avanes, A., Bock, J., Claybaugh, J., Engovatov, D., Hentschel, M., Huang, J., Lee, A. W., Motivala, A., Munir, A. Q., Pelley, S., Povinec, P., Rahn, G., Triantafyllis, S., & Unterbrunner, P. (2016). The Snowflake elastic data warehouse. In Proceedings of the 2016 International Conference on Management of Data (pp. 215–226). ACM. https://doi.org/10.1145/2882903.2903741
3. Airflow: Apache Software Foundation. (n.d.). Apache Airflow [Computer software]. https://airflow.apache.org
4. Plotly+Dash: Plotly Technologies Inc. (n.d.). Dash [Computer software]. https://github.com/plotly/dash
5. Pandas: The pandas development team. (n.d.). pandas-dev/pandas: Pandas [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.3509134

### Data Sources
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


# Running Instructions
### Installing Postgres (if not already installed)
Follow these instructions to set up a local Postgres instance: https://www.postgresql.org/docs/current/tutorial-install.html
### Unzipping Datasets
Extract the data.zip file into the datasets/ directory under the project root directory such that the directories features/, languages/, and phonemes/ are all udner the datasets/ directory.
### Set Up Docker Desktop
Follow these instructions to set up Docker Desktop if it is not done already: https://docs.docker.com/desktop/setup/install/
### Create the Containers
With a terminal in the project directory, enter `docker compose up -d`. This will create and start the Airflow and 
### Get the Airflow Credentials
After the containers have had time to start up, use `docker logs af` and search the logs output for the password generated for the standard 'admin' user.
### Connect to Airflow
In a browser, navigate to http://localhost:8080, and if everything is running correctly, the airflow authentication screen should appear. Enter 'admin' for the username, and the provided password.
### Connect to your local Postgres
Once in Airflow, click on the 'Admin' tab, and then 'Connections' in the submenu. Click '+ Add Connection'. The connection credentials are as follows:
Connection ID: pg_conn
Connection Type: Postgres
Host: host.docker.internal
Login: (your Postgres username)
Password: (your Postgres password)
Port: 5423 (unless your Postgres uses another port)
Database: (your database of choice, default to 'postgres')
### Run the ETL DAG
Click the 'Dags' tab, and run the 'execute' dag with the triangle button. This will first rebuild the database schema, and then perform the ETL operations
### View the Dash report
To view the report, enter `python dashboard.py` in the terminal at the project directory and wait for it to start up. After it has, access the report at http://localhost:8050