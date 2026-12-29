import pytest
import datetime
import math
from project import (
    load_price_data,
    compute_returns,
    compute_cagr,
    annualised_volatility,
    compute_sharpe_ratio,
    compute_max_drawdown,
    compute_portfolio_returns,
    compute_portfolio_values
    )

#Create a function to test the 'load_price_data' function
def test_load_price_data(tmp_path):
    #Import a valid CSV file
    valid_csv = tmp_path / "prices.csv"

    #Insert data into the test CSV file
    valid_csv.write_text(
        "date,AAPL,MSFT\n"
        "2025-01-01,100.0,200.0\n"
        "2025-01-02,105.0,198.0\n",
        encoding = "utf-8",
    )

    dates, prices = load_price_data(valid_csv)

    assert dates == [datetime.date(2025, 1, 1), datetime.date(2025, 1, 2)]
    assert prices == {"AAPL": [100.0, 105.0], "MSFT": [200.0, 198.0]}

    #Test missing 'dates' column
    no_date_csv = tmp_path / "no_date.csv"

    no_date_csv.write_text(
        "AAPL,MSFT\n"
        "100.0,200.0\n"
        "105.0,198.0\n",
        encoding = "utf-8",
    )

    with pytest.raises(ValueError):
        load_price_data(no_date_csv)

    #No asset columns
    no_assets_csv = tmp_path / "no_assets.csv"

    no_assets_csv.write_text(
         "date\n"
        "2025-01-01\n"
        "2025-01-02\n",
        encoding = "utf-8",
    )

    with pytest.raises(ValueError):
        load_price_data(no_assets_csv)

    #Fewer than 2 dates
    one_row_csv = tmp_path / "one_row.csv"

    one_row_csv.write_text(
        "date,AAPL,MSFT\n"
        "2025-01-01,100.0,200.0\n",
        encoding = "utf-8",
    )

    with pytest.raises(ValueError):
        load_price_data(one_row_csv)

#Create a function to test the 'compute_returns' function
def test_compute_returns():
    prices = {
        "AAPL": [100.0, 105.0, 99.75],
        "MSFT": [200.0, 200.0, 210.0],
    }

    returns = compute_returns(prices)

    assert returns["AAPL"] == pytest.approx([0.05, -0.05])
    assert returns["MSFT"] == pytest.approx([0.0, 0.05])

#Create a function to test the 'compute_cagr' function
def test_compute_cagr():
    #Test a period of 4 years to compute the CAGR (assuming 365.25 days in a year)
    dates = [datetime.date(2020, 1, 1), datetime.date(2024, 1, 1)]
    prices = {
        "AAPL": [100, 146.41],
        "MSFT": [200.0, 200.0]
    }

    cagrs = compute_cagr(dates, prices)

    assert cagrs["AAPL"] == pytest.approx(0.10)
    assert cagrs["MSFT"] == pytest.approx(0.0)

    #Test a period with the same start and end date
    same_dates = [datetime.date(2025, 1, 2), datetime.date(2025, 1, 2)]
    with pytest.raises(ValueError):
        compute_cagr(same_dates, prices)

    #Test a period in which dates are reversed
    reversed_dates = [datetime.date(2025, 1, 2), datetime.date(2025, 1, 1)]
    with pytest.raises(ValueError):
        compute_cagr(reversed_dates, prices)

#Create a function to test the 'annualised_volatility' function
def test_annualised_volatility():
    returns = {
        "AAPL": [0.01, -0.01], #stdev = 0.01 * sqrt(2)
        "MSFT": [0.02, 0.02, 0.02] #stdev = 0.0
    }

    vol = annualised_volatility(returns)
    assert vol["AAPL"] == pytest.approx(math.sqrt(0.0002) * math.sqrt(252))
    assert vol["MSFT"] == pytest.approx(0.0)

    #Test custom periods per year
    monthly_vol = annualised_volatility(returns, periods_per_year = 12)
    assert monthly_vol["AAPL"] == pytest.approx(math.sqrt(0.0002) * math.sqrt(12))

    #Test whether fewer than 2 returns raises a ValueError
    with pytest.raises(ValueError):
        annualised_volatility({"AAPL": [0.01]})

#Create a function to test the 'compute_sharpe_ratio' function
def test_compute_sharpe_ratio():
    cagrs = {"AAPL": 0.12, "MSFT": 0.08}
    volatilities = {"AAPL": 0.20, "MSFT": 0.10}

    #Test the function with default risk-free rate (rf_rate = 0.0)
    sharpe_ratios = compute_sharpe_ratio(cagrs, volatilities)
    assert sharpe_ratios["AAPL"] == pytest.approx(0.60)
    assert sharpe_ratios["MSFT"] == pytest.approx(0.80)

    #Test the function with a custom risk-free rate
    sharpe_rf = compute_sharpe_ratio(cagrs, volatilities, rf_rate = 0.02)
    assert sharpe_rf["AAPL"] == pytest.approx(0.50)
    assert sharpe_rf["MSFT"] == pytest.approx(0.60)

    #Test whether 0 volatility raises a ValueError
    with pytest.raises(ValueError):
        compute_sharpe_ratio({"FLAT": 0.05}, {"FLAT": 0.0}, rf_rate=0.02)

#Create a function to test the 'compute_max_drawdown' function
def test_compute_max_drawdown():
    prices = {
        "AAPL": [100.0, 120.0, 90.0, 110.0],  # Peak 120 -> trough 90 = -25%
        "UP": [10.0, 20.0, 30.0],             # Never drops = 0%
    }

    drawdowns = compute_max_drawdown(prices)

    assert drawdowns["AAPL"] == pytest.approx(-0.25)
    assert drawdowns["UP"] == pytest.approx(0.0)

    #Test whether an empty list raises a ValueError
    with pytest.raises(ValueError):
        compute_max_drawdown({"EMPTY": []})

#Create a function to test the 'compute_portfolio_returns' function
def test_compute_portfolio_returns():
    returns = {
        "AAPL": [0.10, -0.05],
        "MSFT": [0.00, 0.10],
    }

    # Period 0: 0.6*0.10 + 0.4*0.00 = 0.06
    # Period 1: 0.6*(-0.05) + 0.4*0.10 = 0.01
    port_returns = compute_portfolio_returns(returns, [0.6, 0.4])
    assert port_returns == pytest.approx([0.06, 0.01])

    #Test whether a ValueErro is raised if the number of weights does not match the number of assets
    with pytest.raises(ValueError):
        compute_portfolio_returns(returns, [1.0])

    #Test whether mismatching asset returns raises a ValueError
    mismatched_returns = {
        "AAPL": [0.10, -0.65],
        "MSFT": [0.00]
    }
    with pytest.raises(ValueError):
        compute_portfolio_returns(mismatched_returns, [0.6, 0.4])

#Create a function to test the 'compute_portfolio_values' function
def test_compute_portfolio_values():
    # Default initial_value = 1.0
    # 1.0 -> 1.0 * 1.10 = 1.10 -> 1.10 * 0.90 = 0.99

    assert compute_portfolio_values([0.10, -0.10]) == pytest.approx([1.0, 1.10, 0.99])

    #Test a custom initial value
    assert compute_portfolio_values([0.10, 0.20], initial_value = 100.0) == pytest.approx(
        [100.0, 110.0, 132.0]
    )

    #Test whether an empty list just returns the initial value
    assert compute_portfolio_values([]) == pytest.approx([1.0])
