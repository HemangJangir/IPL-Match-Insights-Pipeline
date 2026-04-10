import pandas as pd
import dash
from dash import dcc, html
import plotly.express as px

# App setup
app = dash.Dash(__name__)

# Load data
matches = pd.read_csv('matches.csv')
delivery = pd.read_csv('deliveries.csv')

# Drop unnecessary column
if 'umpire3' in matches.columns:
    matches.drop(['umpire3'], axis=1, inplace=True)

# Replace team names
matches.replace([
    'Mumbai Indians','Kolkata Knight Riders','Royal Challengers Bangalore',
    'Deccan Chargers','Chennai Super Kings','Rajasthan Royals',
    'Delhi Daredevils','Gujarat Lions','Kings XI Punjab',
    'Sunrisers Hyderabad','Rising Pune Supergiants',
    'Kochi Tuskers Kerala','Pune Warriors','Rising Pune Supergiant'
], [
    'MI','KKR','RCB','DC','CSK','RR','DD','GL','KXIP','SRH','RPS','KTK','PW','RPS'
], inplace=True)

# Basic stats
totalVenue = matches['city'].nunique()
totalMatchesPlayed = matches.shape[0]
totalUmpires = matches['umpire1'].nunique()
highestWinsTeam = matches['winner'].value_counts().idxmax()
highestWinsNum = matches['winner'].value_counts().max()

# Toss Decision Pie
tossDecision = px.pie(
    matches,
    names='toss_decision',
    title='Toss Decision Distribution',
    hole=0.5
)

# Toss by Year
tossDecisionByYear = px.histogram(
    matches,
    x='season',
    color='toss_decision',
    barmode='group',
    title='Toss Decision by Season'
)

# Toss Wins by Team
toss = matches['toss_winner'].value_counts().reset_index()
toss.columns = ['Team','Wins']

tossDecisionByTeam = px.bar(
    toss,
    x='Team',
    y='Wins',
    title='Toss Wins by Team'
)

# Matches vs Wins
matches_played = pd.concat([matches['team1'], matches['team2']]).value_counts().reset_index()
matches_played.columns = ['Team','Matches']

wins = matches['winner'].value_counts().reset_index()
wins.columns = ['Team','Wins']

df = matches_played.merge(wins, on='Team', how='left').fillna(0)
df['Loss'] = df['Matches'] - df['Wins']

totalMatchesVsWin = px.bar(
    df,
    x='Team',
    y=['Wins','Loss'],
    barmode='stack',
    title='Matches vs Wins'
)

# Runs per season
batsmen = matches[['id','season']].merge(delivery, left_on='id', right_on='match_id')
season_runs = batsmen.groupby('season')['total_runs'].sum().reset_index()

runsBySeason = px.line(
    season_runs,
    x='season',
    y='total_runs',
    title='Runs per Season'
)

# App Layout
app.layout = html.Div([

    html.H1('IPL Data Insights Dashboard', style={'textAlign':'center'}),

    html.Div([
        html.P(f'Total Venues: {totalVenue}'),
        html.P(f'Total Matches: {totalMatchesPlayed}'),
        html.P(f'Total Umpires: {totalUmpires}'),
        html.P(f'Most Wins: {highestWinsTeam} ({highestWinsNum})')
    ], style={'textAlign':'center'}),

    html.H3('Toss Analysis', style={'textAlign':'center'}),

    dcc.Graph(figure=tossDecision),
    dcc.Graph(figure=tossDecisionByYear),
    dcc.Graph(figure=tossDecisionByTeam),

    html.H3('Match Results', style={'textAlign':'center'}),

    dcc.Graph(figure=totalMatchesVsWin),

    html.H3('Runs Analysis', style={'textAlign':'center'}),

    dcc.Graph(figure=runsBySeason)

])

# Run server
if __name__ == '__main__':
    app.run_server(debug=True)