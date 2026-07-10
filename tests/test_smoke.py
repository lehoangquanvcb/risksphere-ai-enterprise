from modules.data_model import generate_portfolio, capital_position

def test_portfolio_and_capital():
    df=generate_portfolio(n=1000,seed=42)
    cap=capital_position(df)
    assert len(df)==1000
    assert cap["RWA"]>0
    assert cap["CAR"]>0
