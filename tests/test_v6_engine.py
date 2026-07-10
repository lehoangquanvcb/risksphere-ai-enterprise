from modules.data_model import CapitalInputs, capital_position, generate_portfolio

def test_transaction_level_engine():
    df=generate_portfolio(100,1)
    assert (df.EAD >= df.On_Balance_Exposure).all()
    assert (df.Credit_RWA >= 0).all()
    cap=capital_position(df,CapitalInputs())
    assert cap['Total RWA'] == cap['Credit RWA'] + cap['Market RWA'] + cap['Operational RWA']
    assert cap['CAR'] > 0
