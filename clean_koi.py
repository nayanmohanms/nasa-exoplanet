import pandas as pd

df = pd.read_csv('koi_data.csv', sep=None, engine='python', on_bad_lines='skip')

df.to_csv('koi_data_clean.csv', index=False)

print('Wrote koi_data_clean.csv', df.shape)