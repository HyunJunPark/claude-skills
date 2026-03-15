#!/usr/bin/env python3
"""
pykrx를 사용하여 한국 주식 차트 데이터를 수집하는 스크립트.

Usage: python get_stock_data.py <ticker_or_name>
Output: JSON with OHLCV data, key levels, trend info
"""

import sys
import json
from datetime import datetime, timedelta


def find_ticker(query):
    """종목명 또는 티커로 종목 코드 찾기"""
    from pykrx import stock

    # 숫자 6자리면 티커로 간주
    if query.isdigit() and len(query) == 6:
        name = stock.get_market_ticker_name(query)
        if isinstance(name, str) and name:
            return query, name

    # 종목명으로 검색
    today = datetime.now().strftime('%Y%m%d')
    for market in ['KOSPI', 'KOSDAQ']:
        try:
            tickers = stock.get_market_ticker_list(today, market=market)
            for ticker in tickers:
                name = stock.get_market_ticker_name(ticker)
                if query in name or name in query:
                    return ticker, name
        except Exception:
            continue

    return None, None


def get_weekly_ohlcv(df_daily):
    """일봉 데이터를 주봉으로 리샘플"""
    import pandas as pd
    df = df_daily.copy()
    df.index = pd.to_datetime(df.index)
    weekly = df.resample('W').agg({
        '시가': 'first',
        '고가': 'max',
        '저가': 'min',
        '종가': 'last',
        '거래량': 'sum'
    }).dropna()
    return weekly


def find_key_levels(df_daily):
    """주요 고점/저점 레벨 탐지"""
    import pandas as pd

    highs = []
    lows = []

    closes = df_daily['종가']
    highs_series = df_daily['고가']
    lows_series = df_daily['저가']

    # 최근 1년 내 주요 고점 (전후 20일 대비 최고)
    window = 20
    for i in range(window, len(df_daily) - window):
        h = highs_series.iloc[i]
        if h == highs_series.iloc[i-window:i+window].max():
            highs.append({
                'date': str(df_daily.index[i]),
                'price': int(h)
            })

    # 최근 1년 내 주요 저점
    for i in range(window, len(df_daily) - window):
        l = lows_series.iloc[i]
        if l == lows_series.iloc[i-window:i+window].min():
            lows.append({
                'date': str(df_daily.index[i]),
                'price': int(l)
            })

    # 최근 3개 고점/저점만
    return highs[-3:], lows[-3:]


def analyze_trend(df_daily):
    """최근 추세 분석"""
    closes = df_daily['종가']
    ma20 = closes.rolling(20).mean().iloc[-1]
    ma60 = closes.rolling(60).mean().iloc[-1]
    ma120 = closes.rolling(120).mean().iloc[-1] if len(closes) >= 120 else None
    current = closes.iloc[-1]

    trend = 'unknown'
    if current > ma20 > ma60:
        trend = 'uptrend'
    elif current < ma20 < ma60:
        trend = 'downtrend'
    else:
        trend = 'sideways'

    return {
        'trend': trend,
        'ma20': round(float(ma20)),
        'ma60': round(float(ma60)),
        'ma120': round(float(ma120)) if ma120 else None,
        'current': int(current),
        'above_ma20': bool(current > ma20),
        'above_ma60': bool(current > ma60),
    }


def main():
    if len(sys.argv) < 2:
        print(json.dumps({'success': False, 'error': 'Usage: python get_stock_data.py <ticker_or_name>'}))
        sys.exit(1)

    query = sys.argv[1]

    try:
        from pykrx import stock
    except ImportError:
        print(json.dumps({'success': False, 'error': 'pykrx not installed. Run: pip install pykrx'}))
        sys.exit(1)

    # 종목 찾기
    ticker, name = find_ticker(query)
    if not ticker:
        print(json.dumps({'success': False, 'error': f'종목을 찾을 수 없습니다: {query}'}))
        sys.exit(1)

    today = datetime.now()
    start_2y = (today - timedelta(days=730)).strftime('%Y%m%d')
    start_1y = (today - timedelta(days=365)).strftime('%Y%m%d')
    end = today.strftime('%Y%m%d')

    # 일봉 2년치
    df = stock.get_market_ohlcv(start_2y, end, ticker)
    if df.empty:
        print(json.dumps({'success': False, 'error': f'가격 데이터를 가져올 수 없습니다: {ticker}'}))
        sys.exit(1)

    df.index = df.index.astype(str)

    # 주봉 변환
    import pandas as pd
    df_pd = stock.get_market_ohlcv(start_2y, end, ticker)
    weekly = get_weekly_ohlcv(df_pd)

    # 최근 26주 주봉
    recent_weekly = []
    for idx, row in weekly.tail(26).iterrows():
        recent_weekly.append({
            'date': str(idx.date()),
            'open': int(row['시가']),
            'high': int(row['고가']),
            'low': int(row['저가']),
            'close': int(row['종가']),
            'volume': int(row['거래량'])
        })

    # 최근 60일 일봉
    recent_daily = []
    for idx, row in df_pd.tail(60).iterrows():
        recent_daily.append({
            'date': str(idx),
            'open': int(row['시가']),
            'high': int(row['고가']),
            'low': int(row['저가']),
            'close': int(row['종가']),
            'volume': int(row['거래량'])
        })

    # 52주 최고/최저
    df_52 = stock.get_market_ohlcv(start_1y, end, ticker)
    high_52w = int(df_52['고가'].max())
    low_52w = int(df_52['저가'].min())
    high_52w_date = str(df_52['고가'].idxmax())
    low_52w_date = str(df_52['저가'].idxmin())

    # 현재가
    current_price = int(df_pd['종가'].iloc[-1])
    current_date = str(df_pd.index[-1])

    # 주요 레벨
    key_highs, key_lows = find_key_levels(df_pd)

    # 추세 분석
    trend_info = analyze_trend(df_pd)

    # 전고점 (최근 52주 최고가)
    prev_high = high_52w
    prev_high_date = high_52w_date

    result = {
        'success': True,
        'ticker': ticker,
        'name': name,
        'current_price': current_price,
        'current_date': current_date,
        'high_52w': high_52w,
        'high_52w_date': high_52w_date,
        'low_52w': low_52w,
        'low_52w_date': low_52w_date,
        'prev_high': prev_high,
        'prev_high_date': prev_high_date,
        'distance_from_high_pct': round((current_price - prev_high) / prev_high * 100, 1),
        'trend': trend_info,
        'key_highs': key_highs,
        'key_lows': key_lows,
        'recent_daily': recent_daily,
        'recent_weekly': recent_weekly
    }

    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
