import pandas as pd
from gas.models import MarketTrade

df = pd.read_csv('./scripts/Normalized_Market_Data.csv', parse_dates=['trade_date'])

for _, row in df.iterrows():
    MarketTrade.objects.create(
        trade_date=row['trade_date'],
        hub_state=row['hub_state'],
        delivery_point=row['delivery_point'],
        product=row['product'],
        contract=row['contract'],
        buy_bid_qty_mmbtu=row['buy_bid_qty_mmbtu'],
        sell_bid_qty_mmbtu=row['sell_bid_qty_mmbtu'],
        trade_price_inr_per_mmbtu=row['trade_price_inr_per_mmbtu'],
        trade_qty_mmbtu=row['trade_qty_mmbtu'],
        best_buy_bid_inr_per_mmbtu=row['best_buy_bid_inr_per_mmbtu'],
        best_sell_bid_inr_per_mmbtu=row['best_sell_bid_inr_per_mmbtu'],
        delivery_days=row['delivery_days']
    )
