import matplotlib.pyplot as plt

def plot_price(df):
    plt.plot(df.index, df.close)
    plt.title("Price Chart")
    plt.xlabel("Time")
    plt.ylabel("Price")
    plt.show()