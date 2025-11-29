import dash
from dash import html, dcc, callback, Input, Output, State
import plotly.graph_objects as go
import numpy as np
from scipy.integrate import odeint

dash.register_page(__name__, path='/modelos-sir', name='Proyecto Práctica', suppress_callback_exceptions=True)

def modelo_gripe_porcina(y, t, N, b, k):
    S, I, R = y
    dSdt = -b * S * I
    dIdt = b * S * I - k * I
    dRdt = k * I
    return dSdt, dIdt, dRdt

def modelo_rumor(y, t, b, k):
    S, I, R = y
    dSdt = -b * S * I
    dIdt = b * S * I - k * I * R
    dRdt = k * I * R
    return dSdt, dIdt, dRdt

def modelo_adopcion_app(y, t, N, beta, gamma, alpha):
    S, I, R = y
    dSdt = -(beta * S * I / N) - alpha * S
    dIdt = (beta * S * I / N) + alpha * S - gamma * I
    dRdt = gamma * I
    return dSdt, dIdt, dRdt

tabs_style = {
    'borderBottom': '1px solid #d6d6d6',
    'padding': '6px',
    'fontWeight': 'bold',
    'backgroundColor': '#f9f9f9'
}
tab_selected_style = {
    'borderTop': '2px solid #6A1B9A',
    'backgroundColor': '#e8e8f2',
    'color': '#6A1B9A',
    'padding': '6px'
}

layout = html.Div(
    className='page-container',  # Usa la clase CSS para el contenedor principal
    children=[
        html.Div(
            style={'maxWidth': '1200px', 'margin': '0 auto'},
            children=[
                html.H2(
                    "Visualización de Modelos de Ecuaciones Diferenciales",
                    className='main-title'  # Usa la clase CSS para el título principal
                ),
                html.Div(
                    className='content',  # Usa la clase CSS para el contenedor de pestañas
                    children=[
                        dcc.Tabs(
                            id="tabs-modelos",
                            value='tab-gripe',
                            style={'marginBottom': '12px', 'borderBottom': 'none'},
                            children=[
                                dcc.Tab(label='1. Gripe Porcina', value='tab-gripe', style=tabs_style, selected_style=tab_selected_style),
                                dcc.Tab(label='2. Propagación de Rumor', value='tab-rumor', style=tabs_style, selected_style=tab_selected_style),
                                dcc.Tab(label='3. Adopción de App', value='tab-app', style=tabs_style, selected_style=tab_selected_style),
                            ]
                        ),
                        html.Div(
                            id='tabs-content-modelos',
                            style={
                                'borderTop': '1px solid #eee',
                                'paddingTop': '18px',
                                'backgroundColor': 'transparent'
                            }
                        )
                    ]
                )
            ]
        )
    ]
)

@callback(Output('tabs-content-modelos', 'children'),
          [Input('tabs-modelos', 'value')])
def render_content(tab):
    if tab == 'tab-gripe':
        left = html.Div([
            html.H3("Gripe Porcina (San Marcos)", className='section-header'),  # Usa clase CSS
            html.P("El modelo SIR simple asume N = S(t) + I(t) + R(t) constante.", className='description-text'),  # Usa clase CSS
            html.Hr(),
            html.Div([
                html.Label("Población Total (N):", className='input-group label'),  # Usa clases CSS
                dcc.Input(id='gripe-n', type='number', value=7138, disabled=True, className='input-field')  # Usa clase CSS
            ], className='input-group'),
            html.Div([
                html.Label("Susceptibles Iniciales (S₀):", className='input-group label'),
                dcc.Input(id='gripe-s0', type='number', value=7137, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Infectados Iniciales (I₀):", className='input-group label'),
                dcc.Input(id='gripe-i0', type='number', value=1, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Recuperados Iniciales (R₀):", className='input-group label'),
                dcc.Input(id='gripe-r0', type='number', value=0, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Tasa de Contacto (b):", className='input-group label'),
                dcc.Input(id='gripe-b', type='number', value=1/7138, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Div([
                    html.Label('Período de Simulación (Días):', className='input-group label'),
                    dcc.Input(id='dias-simulacion-gripe', type='number', value=40, className='input-field')
                ], style={'width': '45%', 'padding': '5px'}),
                html.Div([
                    html.Label('Tasa de Recuperación (k):', className='input-group label'),
                    dcc.Input(id='param-k-gamma-gripe', type='number', value=0.4, step=0.01, className='input-field')
                ], style={'width': '45%', 'padding': '5px'}),
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '10px'}),
            html.Button('Simular Modelo', id='btn-simular-gripe', n_clicks=0, className='btn-generar')  # Usa clase CSS para botón
        ], className='personal-info-card')  # Usa clase CSS para el panel izquierdo

        right = html.Div([
            dcc.Graph(id='grafico-gripe', style={'width': '100%', 'height': '100%'})
        ], className='content')  # Usa clase CSS para el panel derecho

        return html.Div(style={'display': 'flex', 'gap': '20px'}, children=[left, right])

    elif tab == 'tab-rumor':
        left = html.Div([
            html.H3("Propagación de Rumor (Derecho Penal I)", className='section-header'),
            html.P("Modelo: dI/dt = bSI - kIR. N = S(t) + I(t) + R(t) = 275.", className='description-text'),
            html.Hr(),
            html.Div([
                html.Label("Población Total (N):", className='input-group label'),
                dcc.Input(id='rumor-n', type='number', value=275, disabled=True, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Susceptibles Iniciales (S₀):", className='input-group label'),
                dcc.Input(id='rumor-s0', type='number', value=266, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Infectados Iniciales (I₀):", className='input-group label'),
                dcc.Input(id='rumor-i0', type='number', value=1, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Racionales Iniciales (R₀):", className='input-group label'),
                dcc.Input(id='rumor-r0', type='number', value=8, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Tasa de Contacto (b):", className='input-group label'),
                dcc.Input(id='rumor-b', type='number', value=0.004, step=0.001, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Div([
                    html.Label('Período de Simulación (Días):', className='input-group label'),
                    dcc.Input(id='dias-simulacion-rumor', type='number', value=15, className='input-field')
                ], style={'width': '45%', 'padding': '5px'}),
                html.Div([
                    html.Label('Tasa de Recuperación (k):', className='input-group label'),
                    dcc.Input(id='param-k-gamma-rumor', type='number', value=0.01, step=0.01, className='input-field')
                ], style={'width': '45%', 'padding': '5px'}),
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '10px'}),
            html.Button('Simular Modelo', id='btn-simular-rumor', n_clicks=0, className='btn-generar')
        ], className='personal-info-card')

        right = html.Div([
            dcc.Graph(id='grafico-rumor', style={'width': '100%', 'height': '100%'})
        ], className='content')

        return html.Div(style={'display': 'flex', 'gap': '20px'}, children=[left, right])

    elif tab == 'tab-app':
        left = html.Div([
            html.H3("Adopción de App", className='section-header'),
            html.P("Modelo: dS/dt = -βSI/N - αS (α es marketing externo).", className='description-text'),
            html.Hr(),
            html.Div([
                html.Label("Población Total (N):", className='input-group label'),
                dcc.Input(id='app-n', type='number', value=266, disabled=True, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Susceptibles Iniciales (S₀):", className='input-group label'),
                dcc.Input(id='app-s0', type='number', value=261, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Adoptados Iniciales (I₀):", className='input-group label'),
                dcc.Input(id='app-i0', type='number', value=5, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Adopción por Marketing (α):", className='input-group label'),
                dcc.Input(id='app-alpha', type='number', value=0.01, step=0.01, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Label("Tasa de Adopción Social (β):", className='input-group label'),
                dcc.Input(id='app-beta', type='number', value=0.35, step=0.01, className='input-field')
            ], className='input-group'),
            html.Div([
                html.Div([
                    html.Label('Período de Simulación (Días):', className='input-group label'),
                    dcc.Input(id='dias-simulacion-app', type='number', value=120, className='input-field')
                ], style={'width': '45%', 'padding': '5px'}),
                html.Div([
                    html.Label('Tasa de inactividad (γ):', className='input-group label'),
                    dcc.Input(id='param-k-gamma-app', type='number', value=0.08, step=0.01, className='input-field')
                ], style={'width': '45%', 'padding': '5px'}),
            ], style={'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '10px'}),
            html.Button('Simular Modelo', id='btn-simular-app', n_clicks=0, className='btn-generar')
        ], className='personal-info-card')

        right = html.Div([
            dcc.Graph(id='grafico-app', style={'width': '100%', 'height': '100%'})
        ], className='content')

        return html.Div(style={'display': 'flex', 'gap': '20px'}, children=[left, right])

    return html.Div("Seleccione una pestaña para ver el modelo.")

# Callbacks permanecen iguales, ya que no afectan el estilo

@callback(
    Output('grafico-gripe', 'figure'),
    [Input('btn-simular-gripe', 'n_clicks')],
    [State('gripe-n', 'value'),
     State('gripe-s0', 'value'),
     State('gripe-i0', 'value'),
     State('gripe-r0', 'value'),
     State('gripe-b', 'value'),
     State('param-k-gamma-gripe', 'value'),
     State('dias-simulacion-gripe', 'value')]
)
def simular_gripe_porcina(n_clicks, N, S0, I0, R0, b, k, dias):
    if R0 is None:
        R0 = N - S0 - I0
    if R0 < 0:
        R0 = 0
    if dias <= 0: dias = 1
    t = np.linspace(0, dias, int(dias * 10) + 1)
    y0 = S0, I0, R0

    ret = odeint(modelo_gripe_porcina, y0, t, args=(N, b, k))
    S, I, R = ret.T

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=S, mode='lines', name='Susceptibles S(t)', line={'color': 'blue'}))
    fig.add_trace(go.Scatter(x=t, y=I, mode='lines', name='Infectados I(t)', line={'color': 'red'}))
    fig.add_trace(go.Scatter(x=t, y=R, mode='lines', name='Recuperados R(t)', line={'color': 'green'}))

    fig.update_layout(
        title=f'Modelo SIR Gripe Porcina (b={b:.4f}, k={k:.2f})',
        xaxis_title='Tiempo (días)',
        yaxis_title='Número de Personas',
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    fig.update_xaxes(range=[0, dias])
    fig.update_yaxes(range=[0, N])
    return fig

@callback(
    Output('grafico-rumor', 'figure'),
    [Input('btn-simular-rumor', 'n_clicks')],
    [State('rumor-n', 'value'),
     State('rumor-s0', 'value'),
     State('rumor-i0', 'value'),
     State('rumor-r0', 'value'),
     State('rumor-b', 'value'),
     State('param-k-gamma-rumor', 'value'),
     State('dias-simulacion-rumor', 'value')]
)
def simular_rumor(n_clicks, N, S0, I0, R0, b, k, dias):
    if dias <= 0: dias = 1
    t = np.linspace(0, dias, int(dias * 10) + 1)
    y0 = S0, I0, R0

    ret = odeint(modelo_rumor, y0, t, args=(b, k))
    S, I, R = ret.T

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=S, mode='lines', name='Susceptibles S(t)', line={'color': 'blue'}))
    fig.add_trace(go.Scatter(x=t, y=I, mode='lines', name='Propagadores I(t)', line={'color': 'red'}))
    fig.add_trace(go.Scatter(x=t, y=R, mode='lines', name='Racionales R(t)', line={'color': 'green'}))

    fig.update_layout(
        title=f'Modelo SIR Propagación de Rumor (b={b:.4f}, k={k:.2f})',
        xaxis_title='Tiempo (días)',
        yaxis_title='Número de Personas',
        plot_bgcolor='white',
        paper_bgcolor='white'
    )
    fig.update_xaxes(range=[0, dias])
    fig.update_yaxes(range=[0, N])
    return fig

@callback(
    Output('grafico-app', 'figure'),
    [Input('btn-simular-app', 'n_clicks')],
    [State('app-n', 'value'),
     State('app-s0', 'value'),
     State('app-i0', 'value'),
     State('app-alpha', 'value'),
     State('app-beta', 'value'),
     State('param-k-gamma-app', 'value'),
     State('dias-simulacion-app', 'value')],
    prevent_initial_call=False
)
def simular_app(n_clicks, N, S0, I0, alpha, beta, gamma, dias):
    R0 = N - S0 - I0
    if R0 < 0: R0 = 0
    if dias <= 0: dias = 120
    t = np.linspace(0, dias, int(dias * 10) + 1)
    y0 = S0, I0, R0

    ret = odeint(modelo_adopcion_app, y0, t, args=(N, beta, gamma, alpha))
    S, I, R = ret.T

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=S, mode='lines', name='Susceptibles S(t)', line={'color': 'blue', 'width': 2}))
    fig.add_trace(go.Scatter(x=t, y=I, mode='lines', name='Adoptados I(t)', line={'color': 'red', 'width': 2}))
    fig.add_trace(go.Scatter(x=t, y=R, mode='lines', name='No Adoptados R(t)', line={'color': 'green', 'width': 2}))

    fig.update_layout(
        title=f'Modelo SIR Adopción de App (α={alpha:.2f}, β={beta:.2f}, γ={gamma:.2f})',
        xaxis_title='Tiempo (días)',
        yaxis_title='Número de Personas',
        plot_bgcolor='white',
        paper_bgcolor='white',
        hovermode='x unified')
    return fig