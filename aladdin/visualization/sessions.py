def draw_session(ax, high, low, color):
    ax.axhline(high, color=color, linestyle="--")
    ax.axhline(low, color=color, linestyle="--")
    ax.fill_betweenx([low, high], ax.get_xlim()[0], ax.get_xlim()[1], color=color, alpha=0.1)