import yfinance as yf
import pandas as pd
from typing import Dict, Any

def get_financial_metrics(ticker: str) -> Dict[str, Any]:
    """
    Fetches real financial metrics from Yahoo Finance for the given ticker.
    If the ticker is 'DEMO' or the fetch fails, returns a realistic mock dataset.
    """
    ticker_upper = ticker.upper().strip()
    
    # Check for DEMO ticker first
    if ticker_upper == "DEMO":
        return _get_mock_financials("DEMO")
        
    try:
        yf_ticker = yf.Ticker(ticker_upper)
        info = yf_ticker.info
        
        if not info or len(info) < 5:
            # If Yahoo Finance returns empty dict (common for invalid tickers or rate-limits)
            return _get_mock_financials(ticker_upper)

        # Retrieve statements
        financials = yf_ticker.financials
        cashflow = yf_ticker.cashflow
        balance_sheet = yf_ticker.balance_sheet
        
        # Calculate historical revenue growth
        rev_growth_pct = 0.0
        historical_revenues = []
        
        try:
            # Search for row containing 'Revenue' case-insensitively
            rev_row = [idx for idx in financials.index if 'revenue' in str(idx).lower()]
            if rev_row:
                rev_series = financials.loc[rev_row[0]]
                # Series is sorted from newest to oldest usually, let's reverse it to chronological order
                rev_series = rev_series.iloc[::-1]
                historical_revenues = [float(val) for val in rev_series.values if not pd.isna(val)]
                if len(historical_revenues) >= 2:
                    # Compound Annual Growth Rate (CAGR) or simple year-over-year
                    yoy_growths = []
                    for i in range(1, len(historical_revenues)):
                        prev = historical_revenues[i-1]
                        curr = historical_revenues[i]
                        if prev > 0:
                            yoy_growths.append((curr - prev) / prev)
                    if yoy_growths:
                        rev_growth_pct = sum(yoy_growths) / len(yoy_growths)
        except Exception:
            pass

        # Calculate ROIC or ROE
        roe = info.get("returnOnEquity", 0.15)
        roic = info.get("returnOnAssets", 0.10) * 1.5  # Rough proxy if ROIC not explicitly in info
        
        # Free Cash Flow
        fcf = info.get("freeCashflow", 0.0)
        if not fcf and cashflow is not None and not cashflow.empty:
            try:
                fcf_row = [idx for idx in cashflow.index if 'free cash flow' in str(idx).lower()]
                if fcf_row:
                    fcf = float(cashflow.loc[fcf_row[0]].iloc[0])
            except Exception:
                pass

        # Debt to Equity
        debt_to_equity = info.get("debtToEquity", 50.0)  # in percent, e.g. 50 = 50%
        if debt_to_equity is not None:
            debt_to_equity = debt_to_equity / 100.0  # standardise to decimal format: 0.50
        else:
            debt_to_equity = 0.40  # Default proxy

        return {
            "ticker": ticker_upper,
            "company_name": info.get("longName", ticker_upper),
            "market_cap": info.get("marketCap", 1000000000),
            "current_price": info.get("currentPrice", info.get("regularMarketPreviousClose", 100.0)),
            "pe_ratio": info.get("trailingPE", 20.0),
            "ps_ratio": info.get("priceToSalesTrailing12Months", 3.0),
            "pb_ratio": info.get("priceToBook", 2.0),
            "debt_to_equity": debt_to_equity,
            "roe": roe if roe is not None else 0.10,
            "roic": roic if roic is not None else 0.08,
            "free_cash_flow": fcf if fcf is not None else 50000000,
            "operating_margin": info.get("operatingMargins", 0.15),
            "gross_margin": info.get("grossMargins", 0.40),
            "revenue_growth_3yr_avg": rev_growth_pct if rev_growth_pct > 0 else 0.12,
            "beta": info.get("beta", 1.0),
            "is_mock": False
        }
        
    except Exception as e:
        print(f"Error fetching data for {ticker_upper}: {e}. Falling back to mock data.")
        return _get_mock_financials(ticker_upper)

def _get_mock_financials(ticker: str) -> Dict[str, Any]:
    """Generates realistic mockup data for development and fallback cases."""
    # Some specific mocks for testing vetoes and approvals
    ticker_upper = ticker.upper()
    if ticker_upper == "TRASH":
        # Should fail automated reviews due to negative cash flows and excessive debt
        return {
            "ticker": "TRASH",
            "company_name": "Garbage Disposal Ventures Inc.",
            "market_cap": 25000000,
            "current_price": 1.25,
            "pe_ratio": -5.2,
            "ps_ratio": 8.5,
            "pb_ratio": 12.0,
            "debt_to_equity": 8.50,  # 850% debt
            "roe": -0.45,
            "roic": -0.32,
            "free_cash_flow": -12000000,  # Bleeding cash
            "operating_margin": -0.22,
            "gross_margin": 0.08,
            "revenue_growth_3yr_avg": -0.15,  # Shrinking
            "beta": 2.1,
            "is_mock": True
        }
    elif ticker_upper == "VETO_REDO":
        # Has borderline metrics that prompt a revision run
        return {
            "ticker": "VETO_REDO",
            "company_name": "Revision Lab Technologies",
            "market_cap": 850000000,
            "current_price": 42.50,
            "pe_ratio": 45.0,
            "ps_ratio": 15.0,
            "pb_ratio": 6.5,
            "debt_to_equity": 1.2,  # high debt (veto boundary)
            "roe": 0.18,
            "roic": 0.09,  # low ROIC (veto boundary)
            "free_cash_flow": -1500000,  # negative cash flow, triggers revision
            "operating_margin": 0.05,
            "gross_margin": 0.35,
            "revenue_growth_3yr_avg": 0.45,  # high growth
            "beta": 1.5,
            "is_mock": True
        }
    else:
        # Standard "Multi-bagger" candidate (solid financials)
        return {
            "ticker": ticker_upper,
            "company_name": f"{ticker_upper} Multi-Growth Corp",
            "market_cap": 1250000000,
            "current_price": 55.00,
            "pe_ratio": 24.5,
            "ps_ratio": 4.2,
            "pb_ratio": 3.8,
            "debt_to_equity": 0.15,  # very clean balance sheet
            "roe": 0.28,
            "roic": 0.22,  # high return on capital
            "free_cash_flow": 85000000,  # cash flow positive
            "operating_margin": 0.24,
            "gross_margin": 0.58,
            "revenue_growth_3yr_avg": 0.32,  # 32% growth
            "beta": 1.2,
            "is_mock": True
        }
