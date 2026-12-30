"""A read-only Dash interface; all calculations use the rows currently visible to filtering."""
from pathlib import Path
from dash import Dash, Input, Output, dcc, html, dash_table
import plotly.graph_objects as go
from .domain import PROFILES, breed_counts, selected_record

COLUMNS = [("animal_id", "Animal ID"), ("name", "Name"), ("breed", "Breed"), ("age_upon_outcome_in_weeks", "Age at outcome (weeks)"), ("sex_upon_outcome", "Sex / status")]

def figures(rows, ids):
    rows = rows or []
    counts = breed_counts(rows)
    breeds = go.Figure(go.Bar(x=list(counts.values()), y=list(counts), orientation="h", marker_color="#16686b"))
    breeds.update_layout(title="Breeds in the filtered table", xaxis_title="Number of animals", yaxis_title=None, margin=dict(l=15,r=15,t=60,b=45), height=340, paper_bgcolor="white", plot_bgcolor="white", font_family="Arial")
    item = selected_record(rows, ids)
    coordinates = go.Figure()
    if item:
        coordinates.add_trace(go.Scatter(x=[item["location_long"]], y=[item["location_lat"]], mode="markers+text", text=[item["name"]], textposition="top center", marker=dict(color="#bf7937",size=18), hovertemplate="%{text}<br>Longitude %{x}<br>Latitude %{y}<extra></extra>"))
        coordinates.update_xaxes(range=[item["location_long"]-.06,item["location_long"]+.06])
        coordinates.update_yaxes(range=[item["location_lat"]-.06,item["location_lat"]+.06])
    else:
        coordinates.add_annotation(text="No animals match these filters.", x=.5,y=.5,xref="paper",yref="paper",showarrow=False)
        breeds.add_annotation(text="No animals match these filters.",x=.5,y=.5,xref="paper",yref="paper",showarrow=False)
    coordinates.update_layout(title="Selected animal's recorded coordinates",xaxis_title="Longitude",yaxis_title="Latitude",height=340,margin=dict(l=55,r=20,t=60,b=45),paper_bgcolor="white",plot_bgcolor="#f3f7f5",font_family="Arial")
    detail = f"{item['name']} · {item['breed']} · {item['age_upon_outcome_in_weeks']:g} weeks at recorded outcome · {item['animal_id']}" if item else "No animal selected."
    return breeds, coordinates, detail

def table_rows(repository, profile):
    records = repository.read(profile)
    if len(records) > 10000:
        raise ValueError("This local dashboard supports at most 10000 matching records; narrow the source collection.")
    if len({row["animal_id"] for row in records}) != len(records):
        raise ValueError("Animal IDs must be unique for reliable row selection.")
    return [{**row, "id": row["animal_id"]} for row in records]

def create_app(repository, demo=True):
    app = Dash(__name__, assets_folder=str(Path(__file__).parent/"assets"), title="Rescue Candidate Explorer")
    initial = table_rows(repository, "all")
    app.layout = html.Div([
        html.Header([html.Div([html.Span("R",className="brand-mark"),html.Div([html.Strong("Rescue Candidate Explorer"),html.Small("ANIMAL SHELTER DATA WORKSPACE")])],className="brand"),html.Span("SYNTHETIC DEMO" if demo else "CONNECTED MONGODB",className="mode")]),
        html.Main([
            html.Section([html.P("A CLEARER VIEW OF SHELTER RECORDS",className="eyebrow"),html.H1("Explore the records.\nUnderstand the shortlist."),html.P("Filter the sample animals by the course's rescue profiles, inspect breed counts, and select a record to see its coordinates.",className="intro"),html.P("All demo names, IDs, ages and coordinates are fictional. These filters do not establish an animal's fitness for rescue work." if demo else "Read-only dashboard. Course filters create a data shortlist, not an assessment of rescue fitness.",className="notice")],className="hero"),
            html.Section([html.H2("Choose a rescue profile"),dcc.RadioItems(id="profile",options=[{"label":v["label"],"value":k} for k,v in PROFILES.items()],value="all",className="profiles",inline=True),html.Div(id="record-count",className="count",role="status")],className="filter-panel"),
            html.Section([html.Div([html.H2("Animal records"),html.P("Sort a column, type a table filter, or select a row. Charts follow all matching rows, across table pages.")],className="section-title"),dash_table.DataTable(id="animals",columns=[{"id":key,"name":label,"type":"numeric" if key=="age_upon_outcome_in_weeks" else "text"} for key,label in COLUMNS],data=initial,page_size=8,filter_action="native",sort_action="native",sort_mode="multi",row_selectable="single",selected_row_ids=[],selected_rows=[],style_table={"overflowX":"auto"},style_cell={"fontFamily":"Arial","fontSize":13,"padding":"14px","textAlign":"left","whiteSpace":"normal","height":"auto","minWidth":"95px"},style_header={"backgroundColor":"#eaf1ee","fontWeight":"bold","color":"#193e40"},style_data={"backgroundColor":"white","border":"1px solid #e0e7e3"},style_data_conditional=[{"if":{"state":"selected"},"backgroundColor":"#fff2db","border":"1px solid #c49344"}])],className="table-panel"),
            html.Section([html.Div([dcc.Graph(id="breeds",config={"displayModeBar":False})],className="chart-card"),html.Div([dcc.Graph(id="coordinates",config={"displayModeBar":False}),html.P("Coordinate plot only; no external basemap or tile requests.",className="chart-note")],className="chart-card")],className="charts"),
            html.Section([html.P("SELECTED RECORD",className="eyebrow"),html.P(id="selection",className="selection")],className="selection-panel")
        ]),html.Footer("Phillip Hogan · CS340 coursework and maintained portfolio edition · Original scenario: Grazioso Salvare")
    ])
    @app.callback(Output("animals","data"),Output("animals","selected_row_ids"),Output("animals","selected_rows"),Input("profile","value"))
    def choose(profile):
        return table_rows(repository,profile), [], []
    @app.callback(Output("breeds","figure"),Output("coordinates","figure"),Output("selection","children"),Output("record-count","children"),Input("animals","derived_virtual_data"),Input("animals","derived_virtual_selected_row_ids"),Input("animals","data"))
    def summarize(visible, selected, data):
        rows = data if visible is None else visible
        breeds, coordinates, detail = figures(rows, selected)
        return breeds,coordinates,detail,f"{len(rows or [])} animals in the current table filter"
    return app
