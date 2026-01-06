
from json.decoder import NaN

import pandas as pd
import numpy as np


### phase 1 ###

df = pd.read_csv('nepse.csv', usecols=["Date","Close"])

# changing date column from string to date
df['Date'] = pd.to_datetime(df['Date'])
df = df.sort_values(by=['Date'], ascending=True)

df.set_index('Date', inplace=True) # inplace=true Modifies the existing df instead of creating new version of df

df['Close'] = df['Close'].ffill() # forward fill the empty value

### phase 2 ###
## adding moving average

df["MA10"] = df["Close"].rolling(10).mean() # used only 10 and 20 day because of lack of data
df["MA20"] = df["Close"].rolling(20).mean() # optimal to use 20 and 50 day MA

## return the percent change in closing price

df['return'] = df['Close'].pct_change()


### PHASE 3 ###
df['Is_bullish'] = df['return']>0

# THE GOLDEN CROSS STRATEGY #

# 1. Create a signal ( 1= buy/hold, 0=Cash/sell)
df['G_Signal'] = np.where(df['MA10']<df['MA20'], 0, 1)

# 2. Shift the signal by 1 day
# Because You buy at next day open after seeing today's close

df['G_Position'] = df['G_Signal'].shift(1)

## Adding ma5 to the strategy for short term entries

df["MA5"] = df["Close"].rolling(5).mean()

df["MA5_SIGNAL"] = np.where(df["MA5"]<df["Close"], 1, 0)
df['Position_MA5'] = df['MA5_SIGNAL'].shift(1)

# 3. calculate the strategy Return
df['Strategy_return'] = df['G_Position'] * df['return']
df['MA5_return'] = df['Position_MA5'] * df['return']


## Calculate cumulative returns

Market_total = (1+ df['return']).prod() -1
strategy_total = (1+ df['Strategy_return']).prod() -1
MA5_TOTAL = (1+ df['MA5_return']).prod() -1
#
# Why the .prod()?
# When dealing with percentages, you don't just add them (e.g., a 10% gain followed by a 10% loss isn't 0%, it('s actually a 1% total loss).'
# ' We add 1 to each return, multiply them all together (prod), and subtract the 1 back out to get the true growth.)

print(f"Total market return: {Market_total: .2%}")
print(f"Total strategy return: {strategy_total: .2%}")
print(f"Total MA5 return: {MA5_TOTAL: .2%}")



df.drop(  ['MA10','MA20','MA5'], axis=1,inplace=True)
df.dropna(inplace=True)
print(df.to_string())


