import dash
from dash import html, dcc, callback, Input, Output, State
import plotly.graph_objects as go
import requests

dash.register_page(__name__, path="/pagina5", name="Covid-19")

layout = html.Div(className="page-container", style={'padding': '20px', 'backgroundColor': '#E6E6FA', 'display': 'flex', 'flexDirection': 'column', 'height': '100vh'}, children=[
    
    html.Div(style={'display': 'flex', 'justifyContent': 'space-between', 'gap': '20px', 'flex': '1'}, children=[

        html.Div(className="content left", children=[
            html.H2("Dashboard Covid-19", className="title", style={'textAlign': 'center', 'marginBottom': '20px'}),
            
            html.H3("Seleccione Opciones", className="title"),
            
            html.Div(className="input-group", style={'marginBottom': '20px'}, children=[
                html.Label("Seleccione el país:", style={'fontWeight': 'bold', 'color': 'black', 'marginBottom': '10px', 'display': 'block'}),
                dcc.Dropdown(
                    id="dropdown-pais",
                    options=[
                        {"label": "Perú", "value": "Peru"},
                        {"label": "México", "value": "Mexico"},
                        {"label": "Estados Unidos", "value": "USA"},
                        {"label": "Canadá", "value": "Canada"}
                    ],
                    value="Peru",
                    clearable=False,
                    style={'backgroundColor': 'white', 'color': '#333'}
                ),
            ]),
            
            html.Div(className="input-group", style={'marginBottom': '20px'}, children=[
                html.Label("Días histórico:", style={'fontWeight': 'bold', 'color': 'black', 'marginBottom': '10px', 'display': 'block'}),
                dcc.Dropdown(
                    id="dropdown-dias-covid",
                    options=[
                        {"label": "30 días", "value": 30},
                        {"label": "60 días", "value": 60},
                        {"label": "90 días", "value": 90},
                        {"label": "120 días", "value": 120},
                        {"label": "Todo el histórico", "value": "all"}
                    ],
                    value=30,
                    clearable=False,
                    style={'backgroundColor': 'white', 'color': '#333'}
                ),
            ]),
            
            html.Button('Actualizar Datos', id='btn-actualizar-covid', n_clicks=0, className="btn-generar"),
            
            html.Div(id="info-actualizado-covid", style={'textAlign': 'center', 'fontWeight': 'bold', 'color': 'white', 'flex': '1', 'display': 'flex', 'alignItems': 'center', 'justifyContent': 'center'})
        ]),
        
        html.Div(className="content right", children=[
            html.H3("Estadísticas en tiempo real", className="title"),
            
            html.Div(style={'display': 'grid', 'gridTemplateColumns': 'repeat(4, 1fr)', 'gap': '15px', 'marginBottom': '20px'}, children=[
                html.Div(className="personal-info-card", style={'textAlign': 'center'}, children=[
                    html.H4("Total Casos", style={'margin': '0 0 10px 0', 'color': '#6C3BA0'}),
                    html.H2(id="total-casos", style={'margin': '0', 'color': '#6C3BA0'})
                ]),
                
                html.Div(className="personal-info-card", style={'textAlign': 'center'}, children=[
                    html.H4("Casos nuevos", style={'margin': '0 0 10px 0', 'color': '#5B2D82'}),
                    html.H2(id="casos-nuevos", style={'margin': '0', 'color': '#5B2D82'})
                ]),
                
                html.Div(className="personal-info-card", style={'textAlign': 'center'}, children=[
                    html.H4("Total muertes", style={'margin': '0 0 10px 0', 'color': '#6C3BA0'}),
                    html.H2(id="total-muertes", style={'margin': '0', 'color': '#6C3BA0'})
                ]),
                
                html.Div(className="personal-info-card", style={'textAlign': 'center'}, children=[
                    html.H4("Recuperados", style={'margin': '0 0 10px 0', 'color': '#8E44AD'}),
                    html.H2(id="total-recuperados", style={'margin': '0', 'color': '#8E44AD'})
                ])
            ]),
            
            dcc.Graph(id="grafica-covid", style={'height': '450px', 'backgroundColor': 'white', 'borderRadius': '8px'})
        ])
    ])
])

def obtener_datos_pais(pais):
    try:
        url = f"https://disease.sh/v3/covid-19/countries/{pais}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error al obtener datos del país {pais}: {e}")
        return None

def obtener_historico_pais(pais, dias):
    try:
        url = f"https://disease.sh/v3/covid-19/historical/{pais}"
        params = {"lastdays": dias}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Error al obtener histórico del país {pais}: {e}")
        return None

@callback(
    Output("total-casos", "children"),
    Output("casos-nuevos", "children"),
    Output("total-muertes", "children"),
    Output("total-recuperados", "children"),
    Output("grafica-covid", "figure"),
    Output("info-actualizado-covid", "children"),
    Input("btn-actualizar-covid", "n_clicks"),
    State("dropdown-pais", "value"),
    State("dropdown-dias-covid", "value"),
    prevent_initial_call=False
)
def actualizar_dashboard_covid(n_clicks, pais, dias):
    datos_actuales = obtener_datos_pais(pais)
    historico = obtener_historico_pais(pais, dias)

    if not datos_actuales or not historico:
        return "N/A", "N/A", "N/A", "N/A", go.Figure(), "Error al cargar datos"

    total_casos = datos_actuales.get("cases", 0)
    casos_hoy = datos_actuales.get("todayCases", 0)
    total_muertes = datos_actuales.get("deaths", 0)
    total_recuperados = datos_actuales.get("recovered", 0)

    timeline = historico.get("timeline", {})
    casos_historicos = timeline.get("cases", {})
    muertes_historicas = timeline.get("deaths", {})

    fechas = list(casos_historicos.keys())
    valores_casos = list(casos_historicos.values())
    valores_muertes = list(muertes_historicas.values())

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=fechas, y=valores_casos,
        mode='lines', fill='tozeroy',
        name='Casos Totales',
        line=dict(color='#8E44AD', width=2),
        hovertemplate='Fecha: %{x}<br>Casos: %{y:,}<extra></extra>'
    ))

    fig.add_trace(go.Scatter(
        x=fechas, y=valores_muertes,
        mode='lines',
        name='Muertes Totales',
        line=dict(color="#D16363", width=2),
        hovertemplate='Fecha: %{x}<br>Muertes: %{y:,}<extra></extra>'
    ))

    fig.update_layout(
        title=f'<b>Evolución COVID-19 en {pais}</b>',
        xaxis_title='Fecha',
        yaxis_title='Cantidad',
        plot_bgcolor='white',
        paper_bgcolor='white',
        hovermode='x unified',
        font=dict(color='#6C3BA0', family="'Outfit', sans-serif", size=12)
    )

    return (
        f"{total_casos:,}",
        f"{casos_hoy:,}",
        f"{total_muertes:,}",
        f"{total_recuperados:,}",
        fig,
        f"Datos actualizados para {pais}."
    )
