def asia_range(df):
    asia = df.between_time("00:00", "05:00")
    return asia.high.max(), asia.low.min()
