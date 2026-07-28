import dash
from dash import Dash, dcc, html, callback, Input, Output, State, ClientsideFunction, clientside_callback
import dash_bootstrap_components as dbc
from dash_iconify import DashIconify
import dash_mantine_components as dmc
from flask import Flask, redirect, session
from flask_login import LoginManager, logout_user, current_user
import pandas as pd

import database as db
import config as cfg    # importamos las variables de config
from decrypt import decrypt
from utils.auth import User

# stylesheet with the .dbc class to style dcc, DataTable and AG Grid components with a Bootstrap theme
DBC_CSS = "https://cdn.jsdelivr.net/gh/AnnMarieW/dash-bootstrap-templates/dbc.min.css"
LOGO = "./assets/Telefonica_logo.png"


# Initialize Flask server
server = Flask(__name__)
# Updating the Flask Server configuration with Secret Key to encrypt the user session cookie
server.config.update(SECRET_KEY=decrypt(cfg.FLASK_SK))

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(server)


@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)


@login_manager.unauthorized_handler
def unauthorized():
    # Redirect to login page
    return redirect('/login', code=302)


@server.route('/')
@server.route('/overview')
def index_redirect():
    return redirect('/analisis')


app = Dash(__name__, external_stylesheets=[
    dbc.themes.BOOTSTRAP,
    dbc.icons.FONT_AWESOME,
    DBC_CSS],
    title='AURA',
    server=server,
    use_pages=True,  # New in Dash 2.7 - Allows us to register pages
    suppress_callback_exceptions=True
)

Navbar = dmc.Navbar(
    [
        html.Div(id="sidebar-logo"),
        html.Hr(),
        html.Div(
            [
                #dmc.NavLink(
                    # rightSection=dmc.Badge("New", variant="filled", color="red", size="xs",
                    #                        style={"margin-left": "10px", "display": "inline-block"}),
                #    label="Seguimiento",
                #    icon=DashIconify(icon="material-symbols-light:home-outline",
                #                     height=30, color="blue"),
                #    href='/seguimiento',
                #    id='link-1'
                #),
                dmc.NavLink(
                    label="Análisis CAB",
                    icon=DashIconify(icon="material-symbols-light:search",
                                     height=30, color="blue"),
                    href='/analisis',
                    id='link-2'
                ),
                dmc.NavLink(
                    label="Consulta Cobertura",
                    description="3G, 4G y 5G",
                    icon=DashIconify(icon="material-symbols-light:pin-drop-outline-rounded",
                                          height=30, color="blue"),
                    href='/cobertura',
                    id='link-3'
                ),
            ],
            style={'white-space': 'nowrap'}
        )
    ],
    p="md",  # providing medium padding all side
    fixed=False,  # Setting fixed to false
    width={"base": 88},  # Initial size of navbar ie. 300px
    hidden=False,  # we want to hide for smaller screen
    hiddenBreakpoint='md',  # after past medium size navbar will be hidden.
    height='auto',  # providing height of navbar
    id='sidebar',
    style={'transition': 'width 0.3s ease',
           'padding': '20px 16px', 'background-color': 'white'},
)


def serve_layout():
    if not current_user.is_authenticated:
        # Return a client-side redirect to the login page
        return html.Div(
            style={
                'display': 'flex',
                'justify-content': 'center',
                'align-items': 'center',
                'height': '100vh',
                'background-image': 'url(/assets/login-background.png)',
                'background-size': 'cover',
                'background-position': 'center',
                'position': 'absolute',
                'top': 0,
                'left': 0,
                'right': 0,
                'z-index': '1001'
            },
            children=[
                dcc.Location(id='url', refresh=True),
                dmc.Header(
                    height=60,
                    fixed=True,
                    withBorder=False,
                    children=[
                        dmc.Anchor(
                            dmc.Image(
                                src="./assets/Telefonica_White.png", alt="Telefonica", width=135),
                            href="https://www.telefonica.co/",
                        )
                    ],
                    style={"backgroundColor": "transparent", 'display': 'flex', 'justify-content': 'center',
                           'align-items': 'center'}
                ),
                dmc.Paper(
                    style={
                        'padding': '50px',
                        'max-width': '400px',
                        'width': '100%',
                        'text-align': 'center',
                        'background': 'rgba(255, 255, 255, 0.2)',
                        'box-shadow': '0 0 10px rgba(0, 0, 0, 0.5)',
                        'border-radius': '10px',
                    },
                    children=[
                        dcc.Location(id='redirect', refresh=True),
                        dmc.Title(
                            "AURA", order=2,
                            align="center",
                            style={'color': '#fff',
                                   'font-family': 'Roboto', 'font-weight': '300'}
                        ),
                        dmc.Title(
                            "Gestión Casos de Abonado", order=4,
                            align="center",
                            style={'color': '#fff',
                                   'font-family': 'Roboto', 'font-weight': '200'}
                        ),
                        dmc.Space(h=50),
                        dmc.TextInput(
                            id="username",
                            placeholder="Usuario de red",
                            required=True,
                            icon=html.I(className="fa fa-user"),
                            size="sm",
                            radius="md",
                            style={'margin-bottom': '20px'}
                        ),
                        dmc.PasswordInput(
                            id="password",
                            placeholder="Contraseña",
                            required=True,
                            icon=html.I(className="fa fa-lock"),
                            size="sm",
                            radius="md",
                            style={'margin-bottom': '20px'}
                        ),
                        dmc.Space(h=10),
                        dmc.Button(
                            "Iniciar Sesión",
                            id="login-button",
                            style={
                                'width': '150px',
                                'border-radius': '30px',
                                'margin': '0 auto',
                                'display': 'block'
                            }
                        ),
                        dmc.Space(h=20),
                        html.Div(id="login-output")
                    ]
                ),
                dmc.Footer(
                    height=60,
                    fixed=True,
                    withBorder=False,
                    children=[
                        dmc.Divider(color="grey",
                                    style={'max-width': '500px', 'margin': 'auto'}),
                        html.Div(
                            [
                                html.Div(dmc.Text("Hecho en ", size="md",
                                         color="white", align="center", style={'font-family': 'Roboto'}),
                                         style={'display': 'flex', 'justify-content': 'center',
                                                'align-items': 'center'}),
                                html.Div(dmc.Anchor(
                                    dmc.Image(src="./assets/plotly-logomark.png",
                                              width=17, height=17, alt="Plotly Dash"),
                                    href="https://dash.plotly.com/"),
                                    style={'margin': '0 7px', 'display': 'flex',
                                           'justify-content': 'center', 'align-items': 'center'}),
                                html.Div(dmc.Text("por AIOPs Redes Calidad O&M",
                                                  size="md", color="white", align="center",
                                                  style={'font-family': 'Roboto'}),
                                         style={'display': 'flex', 'justify-content': 'center',
                                                'align-items': 'center'})
                            ],
                            style={'height': '100%', 'justify-content': 'center',
                                   'width': '100%', 'display': 'flex'}
                        )

                    ],
                    style={"backgroundColor": "transparent"},
                )
            ]
        )

    print('Leyendo BD')
    df_assigned = db.get_assigned_incidents()
    displayname = ''
    if 'displayname' in session:
        displayname = session['displayname']

    return dmc.MantineProvider(
        theme={
            'fontFamily': "Roboto",
            "components": {
                "NavLink": {'styles': {'label': {'color': '#c2c7d0'}}}
            },
        },
        children=[
            dcc.Store(id='assigned-store',
                      data=pd.DataFrame.to_dict(df_assigned)),
            dcc.Location(id='url', refresh=True),
            dmc.Container([
                Navbar,
                dmc.Container(
                    [
                        dmc.Header(
                            height=67,
                            children=[
                                dbc.Row(
                                    [
                                        dbc.Col(
                                            [
                                                dmc.Text(
                                                    "AURA - Gestión Casos de Abonado", style={'font-weight': '400'}),
                                            ]
                                        ),
                                        dbc.Col(
                                            [
                                                dmc.Text(
                                                    id='username'),
                                                dmc.Menu(
                                                    [
                                                        dmc.MenuTarget(
                                                            dmc.Badge(
                                                                displayname,
                                                                leftSection=dmc.Avatar(
                                                                    src="./assets/user.png",
                                                                    size=25,
                                                                    radius="xl",
                                                                    mr=5,
                                                                ),
                                                                sx={"paddingLeft": 0},
                                                                size="lg",
                                                                radius="xl",
                                                                color="teal",
                                                            )
                                                        ),
                                                        dmc.MenuDropdown(
                                                            [
                                                                dmc.MenuItem("Cerrar sesión",
                                                                             id="logout-button",
                                                                             icon=DashIconify(
                                                                                 icon="material-symbols-light:logout"),
                                                                             n_clicks=0),
                                                            ]
                                                        ),
                                                    ],
                                                    trigger="hover",
                                                    style={
                                                        'width': 'fit-content', 'align-items': 'baseline', 'display': 'flex'},
                                                )
                                            ],
                                            style={"display": "inline-grid",
                                                   "justify-content": "flex-end", 'align-items': 'center'}
                                        )
                                    ],
                                    style={'margin': '10px'},
                                )
                            ], p='10px', style={"backgroundColor": "#fff"}),
                        dash.page_container
                    ],
                    id="page-container",
                    p=0,
                    fluid=True,
                    style={'background-color': '#f5f7fa',
                           'width': '100%', 'margin-right': '2px'}

                )
            ], size='100%', p=0, m=0, style={'display': 'flex'})
        ]
    )


app.layout = serve_layout


clientside_callback(
    ClientsideFunction(
        namespace='clientside',
        function_name='handle_navlink_click'
    ),
    #Output('link-1', 'active'),
    Output('link-2', 'active'),
    Output('link-3', 'active'),
    Input('url', 'pathname')
)


# Callback for handling login
@callback(Output('login-output', 'children'),
          #   Output('redirect', 'pathname'),
          Output('url', 'pathname', allow_duplicate=True),
          Input('login-button', 'n_clicks'),
          State('username', 'value'),
          State('password', 'value'),
          prevent_initial_call=True)
def update_output(n_clicks, username, password):
    if n_clicks > 0:
        auth_msg = User.validate_user(username, password)
        if auth_msg == 'Successfully authenticated':
            return auth_msg, '/analisis'
        return dmc.Alert(auth_msg, color="red", withCloseButton=True), dash.no_update
    return '', dash.no_update


# Callback for handling logout
@callback(Output('url', 'pathname'), Input('logout-button', 'n_clicks'))
def update_page(click):
    if click > 0:
        logout_user()
        return '/login'
    return dash.no_update


if __name__ == "__main__":
    app.run_server(debug=False, port=8085)
