# Portfolio Analytics Calculator
---

#### Video Demo: https://youtu.be/xf9hb0B5jfc

## Description:
This program reads historical asset price data from a CSV file (`date`, followed by one or more asset price columns) and calculates key risk and return metrics for both each individual asset and the combined, weighted portfolio. Using only Python's standard library, it computes period returns, Compound Annual Growth Rate (CAGR), annualised volatility, Sharpe ratio, maximum drawdown, and cumulative portfolio value, then prints the results in a formatted summary table.

It is designed for investors and students who want a lightweight, dependency-free tool to evaluate standalone asset performance alongside the diversification benefits of combining those assets into a single portfolio directly from the terminal.

## Usage:
1. Run the program from the terminal:
    ```bash
    python project.py
    ```

    ### Example input
    ```csv
    date,AAPL,MSFT
    2025-01-01,100.0,200.0
    2025-01-02,105.0,198.0
    2025-01-03,102.9,204.0
    2025-01-06,108.0,210.0
    2025-01-07,106.0,207.9
    ```

    ### Example output:
    ```text
    Asset              CAGR   Volatility     Sharpe Max Drawdown
    ------------------------------------------------------------
    AAPL           3371.32%       63.28%      53.24       -2.00%
    MSFT            957.28%       36.53%      26.15       -1.00%
    ------------------------------------------------------------
    PORTFOLIO      2161.08%       40.34%      53.52       -1.51%
    *Note: The high CAGR figures above reflect annualising a short 6-day sample window.*
    ```

## Project Files:
- **`project.py`**
    - **`main()`**: Prompts the user for the CSV file, asset weights, and risk-free rate, orchestrates the analytics functions, and prints the formatted summary table.
    - **`load_price_data()`**: Reads and validates the input CSV file, returning a list of dates and a dictionary mapping each ticker to its list of historical prices.
    - **`compute_returns()`**: Takes a dictionary of asset price lists and computes the period-over-period return for each asset.
    - **`compute_cagr()`**: Takes the list of dates and the price dictionary to compute the Compound Annual Growth Rate (CAGR) for each asset.
    - **`annualised_volatility()`**: Takes a dictionary of period returns and computes the annualised volatility for each asset (defaulting to 252 trading periods per year).
    - **`compute_sharpe_ratio()`**: Takes dictionaries of CAGRs and annualised volatilities along with a risk-free rate to compute the Sharpe ratio for each asset.
    - **`compute_max_drawdown()`**: Takes a dictionary of asset price lists and computes the largest peak-to-trough percentage drop for each asset.
    - **`compute_portfolio_returns()`**: Takes a dictionary of period returns and a list of portfolio weights to calculate the weighted return for each period.
    - **`compute_portfolio_values()`**: Takes a list of portfolio returns and tracks the cumulative value of the portfolio after each period (defaulting to an initial value of `1.0`).

- **`test_project.py`**: Contains 8 `pytest` unit tests verifying each function in `project.py`, covering both standard calculations and `ValueError` edge cases.

- **`requirements.txt`**: Lists `pytest` as the only external dependency; the core application uses Python's standard library exclusively.

## Design Choices & Assumptions:
- **Standard library only:** The core calculator relies exclusively on Python's standard library (`csv`, `datetime`, `math`, `statistics`, and `sys`), since it provides everything needed to parse price data and compute all asset and portfolio metrics.

- **Annualisation conventions:** CAGR assumes **365.25 calendar days** per year to account for leap years, while annualised volatility defaults to **252 trading days** per year (configurable via `periods_per_year` parameter).

- **Input validation & error handling:** To prevent silent errors or misleading results, the program validates inputs and raises errors for missing `date` or asset columns, fewer than two dates, reversed or duplicate dates, invalid numeric values, mismatched weight counts or return lengths, and zero volatility when calculating the Sharpe ratio.

## Running the Tests:
Install the testing dependency and run the test suite with:
```bash
pip install -r requirements.txt
pytest test_project.py
```
