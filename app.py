from dash import Dash, html, dcc, Input, Output
import plotly.express as px
import pandas as pd

# 1. Загрузка датасета gapminder
df = px.data.gapminder()

# Доступные числовые меры для осей
numeric_measures =[
    {'label': 'Ожидаемая продолжительность жизни', 'value': 'lifeExp'},
    {'label': 'Численность населения', 'value': 'pop'},
    {'label': 'ВВП на душу населения', 'value': 'gdpPercap'}
]

# Инициализация приложения
app = Dash(__name__)
server = app.server

app.layout = html.Div([
    html.H1("Gapminder Dashboard", style={'textAlign': 'center', 'fontFamily': 'Arial'}),

    #Линейный график
    html.Div([
        html.H3("1. Сравнение стран (Линейный график)", style={'fontFamily': 'Arial'}),
        
        #Выбор нескольких стран
        html.Label("Выберите страны:"),
        dcc.Dropdown(
            id='country-select',
            options=[{'label': c, 'value': c} for c in df['country'].unique()],
            value=['Canada', 'United States', 'Mexico'], # Значения по умолчанию
            multi=True
        ),
        
        html.Label("Выберите метрику для оси Y:", style={'marginTop': '10px'}),
        dcc.Dropdown(
            id='line-y-axis',
            options=numeric_measures,
            value='lifeExp',
            clearable=False
        ),
        
        # ДИАГРАММА 1
        dcc.Graph(id='line-chart')
    ], style={'padding': '20px', 'border': '1px solid #ddd', 'borderRadius': '5px', 'marginBottom': '20px'}),


    #Кросс-фильтр (Год)
    html.Div([
        html.H3("Общий фильтр по годам (для диаграмм ниже)", style={'fontFamily': 'Arial'}),
        
        #Выбор года
        dcc.Slider(
            id='year-slider',
            min=df['year'].min(),
            max=df['year'].max(),
            step=None,
            marks={str(year): str(year) for year in df['year'].unique()},
            value=df['year'].max() # По умолчанию последний год
        )
    ], style={'padding': '20px', 'backgroundColor': '#f9f9f9', 'border': '1px solid #ddd', 'borderRadius': '5px', 'marginBottom': '20px'}),


    #Пузырьковая диаграмма
    html.Div([
        html.H3("2. Пузырьковая диаграмма", style={'fontFamily': 'Arial'}),
        
        html.Div([
            html.Div([
                html.Label("Ось X:"),
                dcc.Dropdown(id='bubble-x', options=numeric_measures, value='gdpPercap', clearable=False)
            ], style={'width': '32%', 'display': 'inline-block'}),
            
            html.Div([
                html.Label("Ось Y:"),
                dcc.Dropdown(id='bubble-y', options=numeric_measures, value='lifeExp', clearable=False)
            ], style={'width': '32%', 'display': 'inline-block', 'marginLeft': '2%'}),
            
            html.Div([
                html.Label("Радиус (размер):"),
                dcc.Dropdown(id='bubble-size', options=numeric_measures, value='pop', clearable=False)
            ], style={'width': '32%', 'display': 'inline-block', 'marginLeft': '2%'}),
        ]),
        
        # ДИАГРАММА 2
        dcc.Graph(id='bubble-chart')
    ], style={'padding': '20px', 'border': '1px solid #ddd', 'borderRadius': '5px', 'marginBottom': '20px'}),


#Топ-15 и Круговая диаграмма
    html.Div([
        html.Div([
            html.H3("3. Топ-15 стран по популяции", style={'fontFamily': 'Arial'}),
            # ДИАГРАММА 3
            dcc.Graph(id='top15-chart')
        ], style={'width': '48%', 'display': 'inline-block'}),
        
        html.Div([
            html.H3("4. Популяция по континентам", style={'fontFamily': 'Arial'}),
            # ДИАГРАММА 4
            dcc.Graph(id='pie-chart')
        ], style={'width': '48%', 'display': 'inline-block', 'float': 'right'})
    ], style={'padding': '20px', 'border': '1px solid #ddd', 'borderRadius': '5px', 'marginBottom': '20px'})
])

#КОЛЛБЭКИ

#Обновление линейного графика
@app.callback(
    Output('line-chart', 'figure'),[Input('country-select', 'value'),
     Input('line-y-axis', 'value')]
)
def update_line_chart(selected_countries, y_axis):
    if not selected_countries:
        return px.line(title="Выберите хотя бы одну страну")
    
    dff = df[df['country'].isin(selected_countries)]
    fig = px.line(dff, x='year', y=y_axis, color='country', markers=True,
                  title=f"Динамика показателя '{y_axis}' по годам")
    return fig

#Обновление пузырьковой диаграммы
@app.callback(
    Output('bubble-chart', 'figure'),[Input('year-slider', 'value'),
     Input('bubble-x', 'value'),
     Input('bubble-y', 'value'),
     Input('bubble-size', 'value')]
)
def update_bubble_chart(selected_year, x_axis, y_axis, size_axis):
    dff = df[df['year'] == selected_year]
    fig = px.scatter(dff, x=x_axis, y=y_axis, size=size_axis, color='continent',
                     hover_name='country', size_max=60,
                     title=f"Пузырьковая диаграмма за {selected_year} год")
    return fig

#Обновление Топ-15 стран
@app.callback(
    Output('top15-chart', 'figure'),
    Input('year-slider', 'value')
)
def update_top15_chart(selected_year):
    dff = df[df['year'] == selected_year]
    # Сортируем по населению по убыванию и берём топ-15
    dff_top15 = dff.sort_values(by='pop', ascending=False).head(15)
    fig = px.bar(dff_top15, x='country', y='pop', color='continent',
                 title=f"Топ-15 самых населенных стран ({selected_year})")
    return fig

#Обновление круговой диаграммы
@app.callback(
    Output('pie-chart', 'figure'),
    Input('year-slider', 'value')
)
def update_pie_chart(selected_year):
    dff = df[df['year'] == selected_year]
    fig = px.pie(dff, values='pop', names='continent',
                 title=f"Доли континентов в населении Земли ({selected_year})")
    return fig

if __name__ == '__main__':
    app.run(debug=True)