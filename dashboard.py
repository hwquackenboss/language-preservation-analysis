import os
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dash_table, dcc, html
from sqlalchemy import create_engine
from dotenv import load_dotenv

os.chdir(os.path.dirname(__file__))

# build engine
load_dotenv()
user = os.environ.get('POSTGRES_USER') 
password = os.environ.get('POSTGRES_PASSWORD')  
engine = create_engine(f'postgresql+psycopg2://{user}:{password}@localhost:5432/postgres')


# pull data
language_df = pd.read_sql('select * from language.language;', con=engine)
languoid_df = pd.read_sql('select * from language.languoid;', con=engine)
map_df = languoid_df.merge(language_df, right_on='language_id', left_on='languoid_id', how='outer')
print(len(map_df))

# graphics
map = px.scatter_map(
  languoid_df,
  lat='latitude',
  lon='longitude',
  hover_name='languoid_name',
  zoom=6,
  height=1000,
)
map.update_layout(map_style="open-street-map", margin={"r": 0, "t": 0, "l": 0, "b": 0})

# dcc
table_company = dash_table.DataTable(
  data=language_df.to_dict('records'), # type: ignore[arg-type]
  page_size=25, 
  sort_action='native')


# build app
app = Dash()
app.layout = [dcc.Graph(id='map-graph', figure=map)]


if __name__ == '__main__':
  app.run(debug=True)