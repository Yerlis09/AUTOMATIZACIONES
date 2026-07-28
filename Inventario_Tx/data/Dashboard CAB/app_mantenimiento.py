from dash import Dash, html


DBC_CSS = "https://cdn.jsdelivr.net/gh/AnnMarieW/dash-bootstrap-templates/dbc.min.css"

app = Dash(__name__, title='AURA')

style = {'font-family': 'Roboto', 'textAlign': 'center', 'margin': '50px'}

server = app.server

app.layout = html.Div([
    html.H1(children='⚠️ AURA en mantenimiento ⚠️', style=style),
    html.P("Estamos realizando mejoras en nuestro sitio web para ofrecerte una mejor experiencia.\
            Pedimos disculpas por cualquier inconveniente que esto pueda causar y agradecemos tu paciencia.",
           style=style),

    html.P("Por favor, vuelve a visitarnos más tarde. ¡Gracias por tu comprensión!""",
           style=style),
])

if __name__ == '__main__':
    app.run(debug=False)
