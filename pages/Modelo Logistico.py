import dash
from dash import html, dcc, Input, Output, State, callback
import numpy as np
import plotly.graph_objects as go

dash.register_page(__name__, path="/clase2", name="Modelo Logistico")

#### Layout ###

layout = html.Div(children=[
    # contenedor izquierdo
    html.Div([ 
        html.H2("Parámetros del modelo", className='title'),
        
        html.Div([
            html.Label("Poblacion inicial P(0):"),
            dcc.Input(id="input-p0", type="number", value=200, className='input-field')
        ], className="input-group"),

        html.Div([
            html.Label("Tasa de crecimiento (r):"),
            dcc.Input(id="input-r", type="number", value=0.04, className="input-field")
        ], className="input-group"),

        html.Div([
            html.Label("Capacidad de carga (K):"),
            dcc.Input(id="input-K", type="number", value=750, className='input-field')
        ], className="input-group"),

        html.Div([
            html.Label("Tiempo máximo (t):"),
            dcc.Input(id="input-t", type="number", value=100, className="input-field")
        ], className="input-group"),

        html.Button("Generar gráfica", id="btn-generar", className="btn-generar")
    ], className="content left"),

    #Contenedor derecho
    html.Div([ 
        html.H2("Gráfica", className="title"),

        dcc.Graph(
            id="grafica-poblacion1",
            style={"height": "350px",'width':'100%'},
        ),
    ], className="content right")
], className="page-container") 


#### Callbacks ####
@callback(
    Output('grafica-poblacion1', 'figure'),
    Input('btn-generar', 'n_clicks'),
    State('input-p0', 'value'),
    State('input-r','value'),
    State('input-K','value'),
    State('input-t','value'),
    prevent_initial_call=False
)

def actualizar_grafica(n_clicks, p0, r, k, t_max):
    # Generar los valores de tiempo
    t = np.linspace(0, t_max, 20)

    # Ecuacion
    P = (p0 * k * np.exp(r * t)) /((k - p0) + p0 * np.exp(r * t))

    # Crear gráfico de la poblacion
    trace_poblacion = go.Scatter(
        x=t,
        y=P,
        mode='lines+markers',
        name='Población P(t)',
        line=dict(
            color='#9333ea',
            width=2
        ),
        marker=dict(
            color="#774ca4", 
            size=6, 
            symbol='circle'
        ),
        hovertemplate='t: %{x:.2f}<br>P(t): %{y:.2f}<extra></extra>'
    )

    # Crear gráfico de la capacidad de carga
    trace_capacidad = go.Scatter(
        x=[0, t_max],
        y=[k, k],
        mode='lines',
        name='Capacidad de carga K',
        line=dict(
            color='#7e22ce',
            width=2,
            dash='dot'
        ),
        hovertemplate='K: %{y:.2f}<extra></extra>'
    )

    fig= go.Figure(data=[trace_poblacion, trace_capacidad])

    fig.update_layout(
        title=dict(
            text='<b>Modelo Logístico de crecimiento poblacional</b>',
            font=dict(
                size=20,
                color='#6b21a8'
            ),
            x=0.5, 
            y=0.93
        ),
        xaxis_title='Tiempo (t)',
        yaxis_title='Población P(t)',
        margin=dict(l=40, r=40, t=70, b=40),
        paper_bgcolor='white',
        plot_bgcolor='white',
        font=dict(
            family='Outfit',
            size=11,
            color='black'
        ),
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
        )
    )


    fig.update_xaxes(
        showgrid=True, gridwidth=1, gridcolor='#f3e8ff',  
        zeroline=True, zerolinewidth=2, zerolinecolor='#7e22ce',  
        showline=True, linecolor='black', linewidth=2, mirror=True,
        range=[0, t_max]
    )

    fig.update_yaxes(
        showgrid=True, gridwidth=1, gridcolor='#f3e8ff',  
        zeroline=True, zerolinewidth=2, zerolinecolor='#7e22ce', 
        showline=True, linecolor='black', linewidth=2, mirror=True,
        range=[0, k * 1.1]  
    )

    return fig
