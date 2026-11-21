"""Shared chart style (dataviz reference palette, light mode) and event markers."""
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

SERIES = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#008300', '#6250d6', '#e34948']
INK, INK2, GRID, SURFACE = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
DIVERGING = LinearSegmentedColormap.from_list('bwr_ref', ['#2a78d6', '#f0efec', '#e34948'])
SEQUENTIAL = LinearSegmentedColormap.from_list('blue_ref', ['#cde2fb', '#3987e5', '#0d366b'])


def setup():
    plt.rcParams.update({
        'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE,
        'axes.prop_cycle': plt.cycler(color=SERIES), 'axes.edgecolor': GRID, 'axes.labelcolor': INK2,
        'axes.titlecolor': INK, 'axes.titlesize': 12, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
        'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6, 'axes.spines.top': False,
        'axes.spines.right': False, 'xtick.color': INK2, 'ytick.color': INK2, 'lines.linewidth': 1.4,
        'legend.frameon': False, 'font.size': 10, 'figure.dpi': 110, 'figure.constrained_layout.use': True})


def event_lines(ax, events, date_col='news', label=True, color=INK2, ls='--'):
    """Dashed vertical line per event, labelled with its short id at the top of the axis."""
    for _, e in events.iterrows():
        d = e[date_col]
        if d != d: continue  # NaT
        ax.axvline(d, color=color, ls=ls, lw=0.9, alpha=0.8)
        if label:
            ax.annotate(e['short'], (d, 1), xycoords=('data', 'axes fraction'), xytext=(2, -2),
                        textcoords='offset points', fontsize=7.5, color=INK2, va='top', rotation=90)
