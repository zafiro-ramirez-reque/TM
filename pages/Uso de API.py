import dash
from dash import html, dcc, callback, Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import requests
import datetime

dash.register_page(__name__, path='/uso-de-api', name='Uso de API', suppress_callback_exceptions=True)

def obtener_datos_poblacion_wb(codigo_pais='PE', indicador='SP.POP.TOTL', fecha_inicio=1960):
    try:
        url = f"http://api.worldbank.org/v2/country/{codigo_pais}/indicator/{indicador}"
        params = {
            'format': 'json',
            'date': f'{fecha_inicio}:{datetime.datetime.now().year}',
            'per_page': 1000
        }
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        
        datos_json = response.json()
        
        if len(datos_json) > 1 and datos_json[1]:
            data = datos_json[1]
            registros = [
                {'Año': int(item['date']), 'Poblacion': item['value']}
                for item in data if item['value'] is not None
            ]
            return pd.DataFrame(registros).sort_values(by='Año')
        return pd.DataFrame()
        
    except requests.RequestException as e:
        print(f"Error al obtener datos del Banco Mundial: {e}")
        return pd.DataFrame()
    except Exception as e:
        print(f"Error al procesar los datos: {e}")
        return pd.DataFrame()

layout = html.Div(className="page-container", style={'padding': '20px', 'backgroundColor': '#E6E6FA', 'display': 'flex', 'flexDirection': 'column', 'height': '100vh'}, children=[
    
    html.Div(style={'display': 'flex', 'justifyContent': 'space-between', 'gap': '20px', 'flex': '1', 'marginBottom': '40px'}, children=[
        html.Div(className="content left", children=[
            html.H2("Crecimiento de Población (API)", className="title", style={'textAlign': 'center', 'marginBottom': '20px'}),
            
            html.H3("Seleccione Opciones", className="title"),
            
            html.Div(className="input-group", style={'marginBottom': '20px'}, children=[
                html.Label("Seleccione el país:", style={'fontWeight': 'bold', 'color': 'black', 'marginBottom': '10px', 'display': 'block'}),
                dcc.Dropdown(
                    id='dropdown-pais-combined',
                    options=[
                        {'label': 'Perú', 'value': 'PER'},
                        {'label': 'México', 'value': 'MEX'},
                        {'label': 'Estados Unidos', 'value': 'USA'},
                        {'label': 'Mundo', 'value': 'WLD'}
                    ],
                    value='PER',
                    clearable=False,
                    style={'backgroundColor': 'white', 'color': '#333'}
                ),
            ]),
            
            html.Button('Cargar Datos', id='btn-cargar-combined', n_clicks=0, className="btn-generar"),
            
            html.Div(id='estado-carga-combined', style={'textAlign': 'center', 'fontWeight': 'bold', 'color': 'white', 'flex': '1', 'display': 'flex', 'alignItems': 'center', 'justifyContent': 'center'})
        ]),
        
        html.Div(className="content right", children=[
            html.H3("Gráfica de Población Histórica", className="title"),
            
            dcc.Graph(id='grafico-poblacion-combined', style={'height': '520px', 'backgroundColor': 'white', 'borderRadius': '8px'})
        ])
    ]),
    
    html.Div(style={'display': 'flex', 'justifyContent': 'space-between', 'gap': '20px', 'flex': '1', 'marginBottom': '40px'}, children=[
        html.Div(className="content left", children=[
            html.H2("Datos de Clima", className="title"),
            html.H3("Ingresa una Ciudad", className="section-header"),

            html.Div([
                html.Label("Ciudad:", className="label"),
                dcc.Input(id="input-ciudad-combined", type="text", placeholder="Ej: Lima", className="input-field")
            ], className="input-group"),

            html.Button("Obtener Clima", id="btn-obtener-clima-combined", className="btn-generar", style={'marginTop': '20px'}),
        ]),
        
        html.Div(className="content right", children=[
            html.H2("Resultado del Clima", className="title"),
            html.Div(id="resultado-clima-combined", style={'padding': '20px', 'backgroundColor': 'white', 'borderRadius': '12px', 'boxShadow': '0 8px 24px rgba(0,0,0,0.12)'}),
            dcc.Graph(id="grafica-clima-combined", style={"height": "400px", "width": "100%"}),
        ])
    ]),
    
    html.Div(style={'display': 'flex', 'justifyContent': 'space-between', 'gap': '20px', 'flex': '1'}, children=[
        html.Div(className="content left", children=[
            html.H2("Mapa de Ubicación", className="title"),
            html.P("El mapa se actualiza automáticamente con la ciudad seleccionada en la sección de clima.", style={'textAlign': 'center', 'color': 'black'}),
        ]),
        
        html.Div(className="content right", children=[
            html.H3("Mapa Interactivo", className="title"),
            dcc.Graph(id="mapa-ubicacion-combined", style={"height": "400px", "width": "100%"}),
        ])
    ])
])

@callback(
    [Output('grafico-poblacion-combined', 'figure'),
     Output('estado-carga-combined', 'children')],
    Input('btn-cargar-combined', 'n_clicks'),
    State('dropdown-pais-combined', 'value'),
    prevent_initial_call=False
)
def actualizar_grafico_poblacion(n_clicks, codigo_pais):
    if n_clicks == 0 and not dash.callback_context.triggered:
         df = obtener_datos_poblacion_wb(codigo_pais=codigo_pais)
    else:
         df = obtener_datos_poblacion_wb(codigo_pais=codigo_pais)

    if df.empty:
        fig = go.Figure().add_annotation(
            text=f" No se pudieron obtener datos de población para el código {codigo_pais}.",
            xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False, font=dict(size=18, color="red")
        )
        fig.update_layout(plot_bgcolor='white', paper_bgcolor='white')
        return fig, f"Error de carga de datos para {codigo_pais}."

    fig = go.Figure(data=[
        go.Scatter(
            x=df['Año'], 
            y=df['Poblacion'], 
            mode='lines+markers',
            name=f'Población Total ({codigo_pais})',
            line={'color': '#4B0082', 'width': 3} 
        )
    ])
    
    fig.update_layout(
        title=f'Población Histórica ({codigo_pais})',
        xaxis_title='Año',
        yaxis_title='Población (Total)',
        hovermode="x unified",
        plot_bgcolor='white',
        paper_bgcolor='white',
    )

    return fig, f"✅ Datos de población para {codigo_pais} cargados exitosamente hasta {df['Año'].max()}."

@callback(
    [Output("resultado-clima-combined", "children"), 
     Output("grafica-clima-combined", "figure"), 
     Output("mapa-ubicacion-combined", "figure")],
    Input("btn-obtener-clima-combined", "n_clicks"),
    State("input-ciudad-combined", "value"),
    prevent_initial_call=True
)
def obtener_clima_y_mapa(n_clicks, ciudad):
    if not ciudad:
        return "Por favor, ingresa una ciudad.", go.Figure(), go.Figure()

    api_key = "04db21a3b8391500668163d97343238d"  
    url = f"http://api.openweathermap.org/data/2.5/weather?q={ciudad}&appid={api_key}&units=metric&lang=es"

    try:
        response = requests.get(url)
        data = response.json()

        if response.status_code == 200:
            temp = data['main']['temp']
            humedad = data['main']['humidity']
            descripcion = data['weather'][0]['description']
            viento = data['wind']['speed']
            lat = data['coord']['lat']
            lon = data['coord']['lon']

            resultado = html.Div([
                html.H3(f"Clima en {ciudad}", style={'textAlign': 'center', 'marginBottom': '20px'}),
                html.P(f"Temperatura: {temp}°C"),
                html.P(f"Humedad: {humedad}%"),
                html.P(f"Descripción: {descripcion.capitalize()}"),
                html.P(f"Velocidad del Viento: {viento} m/s"),
                html.P(f"Coordenadas: Lat {lat}, Lon {lon}"),
            ])

            fig_clima = go.Figure()
            fig_clima.add_trace(go.Bar(
                x=['Temperatura', 'Humedad', 'Viento'],
                y=[temp, humedad, viento],
                marker_color=['#d8b4fe', '#9333ea', '#7e22ce']
            ))
            fig_clima.update_layout(
                title="Datos Climáticos",
                xaxis_title="Parámetros",
                yaxis_title="Valores",
                plot_bgcolor='white',
                paper_bgcolor='white',
                font=dict(family="Outfit", size=12, color="black")
            )

            fig_mapa = go.Figure(go.Scattermapbox(
                lat=[lat],
                lon=[lon],
                mode='markers',
                marker=go.scattermapbox.Marker(size=14, color='red'),
                text=[f"{ciudad} - {descripcion.capitalize()}"],
            ))
            fig_mapa.update_layout(
                mapbox_style="open-street-map",
                mapbox_center_lat=lat,
                mapbox_center_lon=lon,
                mapbox_zoom=10,
                title=f"Ubicación de {ciudad}",
                margin={"r":0,"t":0,"l":0,"b":0}
            )

            return resultado, fig_clima, fig_mapa
        else:
            return f"Error: {data.get('message', 'Ciudad no encontrada')}", go.Figure(), go.Figure()
    except Exception as e:
        return f"Error al conectar con la API: {str(e)}", go.Figure(), go.Figure()
