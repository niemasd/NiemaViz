#! /usr/bin/env python3
'''
NiemaViz: Niema's data visualization tool
'''


# standard imports
from gzip import open as gopen
from pathlib import Path
from sys import argv, stderr, stdin
import argparse

# constants
VERSION = '1.0.0'
DEFAULT_KIND_1D = 'kde'
DEFAULT_KIND_2D_CAT = 'violin'
DEFAULT_KIND_2D_NUM = 'scatter'
KINDS = {
    '1D': {'ecdf', 'hist', 'kde'},
    '2D_num': {'kde', 'line', 'scatter'},
    '2D_cat': {'box', 'boxen', 'strip', 'swarm', 'violin'}
}

# print error message and exit
def error(s, prefix='[ERROR] ', end='\n', file=stderr, exitcode=1):
    print(f'{prefix}{s}', end=end, file=file); exit(exitcode)

# import matplotlib
try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:
    error("Unable to import 'matplotlib': pip install matplotlib")

# import pandas
try:
    from pandas import read_csv
    from pandas.api.types import is_numeric_dtype
except ModuleNotFoundError:
    error("Unable to import 'pandas': pip install pandas")

# import seaborn
try:
    from seaborn import catplot, displot, relplot
except ModuleNotFoundError:
    error("Unable to import 'seaborn': pip install seaborn")

# open a file
def open_file(path, mode='rt'):
    if not isinstance(path, Path):
        path = Path(path)
    if not path.is_file():
        error(f"File not found: {path}")
    if path.suffix.lower() == '.gz':
        return gopen(path, mode=mode)
    else:
        return open(path, mode=mode)

# parse user args
def parse_args():
    # parse user args
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('-i', '--input', required=False, type=str, default='stdin', help="Input Data File")
    parser.add_argument('-d', '--delim', required=False, type=str, default=None, help="Column Delimiter")
    parser.add_argument('-x', '--x_col', required=False, type=str, default=None, help="X-Axis Column")
    parser.add_argument('-y', '--y_col', required=False, type=str, default=None, help="Y-Axis Column")
    parser.add_argument('-g', '--g_col', required=False, type=str, default=None, help="Group (Hue) Column")
    parser.add_argument('-k', '--kind', required=False, type=str, default=None, help=f'''Kind of Plot ({'; '.join(f"{k}: {', '.join(sorted(v))}" for k, v in sorted(KINDS.items()))})''') # TODO
    parser.add_argument('-t', '--title', required=False, type=str, default=None, help="Title")
    parser.add_argument('-xl', '--x_label', required=False, type=str, default=None, help="X-Axis Label")
    parser.add_argument('-yl', '--y_label', required=False, type=str, default=None, help="Y-Axis Label")
    parser.add_argument('-xm', '--x_min', required=False, type=float, default=None, help="X-Axis Minimum")
    parser.add_argument('-xM', '--x_max', required=False, type=float, default=None, help="X-Axis Maximum")
    parser.add_argument('-ym', '--y_min', required=False, type=float, default=None, help="Y-Axis Minimum")
    parser.add_argument('-yM', '--y_max', required=False, type=float, default=None, help="Y-Axis Maximum")
    parser.add_argument('-o', '--output', required=False, type=str, default=None, help="Output Plot File")
    parser.add_argument('-v', '--version', action='store_true', help="Print Version and Exit")
    args = parser.parse_args()

    # check user args before returning
    if args.version:
        error(f"NiemaViz v{VERSION}", prefix='', exitcode=0)
    if args.input == 'stdin':
        args.input = stdin
    else:
        args.input = open_file(args.input, mode='rt')
    if args.output is not None:
        args.output = Path(args.output)
        if args.output.exists():
            error(f"Output exists: {args.output}")
    if args.x_col is not None:
        try:
            args.x_col = int(args.x_col)
        except:
            pass
    if args.y_col is not None:
        try:
            args.y_col = int(args.y_col)
        except:
            pass
    if args.g_col is not None:
        try:
            args.g_col = int(args.g_col)
        except:
            pass
    return args

# main program logic
def main():
    # set things up
    args = parse_args()
    df = read_csv(args.input, sep=args.delim, engine='python')

    # handle single vs. multiple column input
    if len(df.columns) == 1:
        args.x_col = df.columns[0]
        args.y_col = None
    elif args.x_col is None:
        error("Multiple columns in input data, so must specify x-axis column (-x/--x_col)")

    # 1D plot
    if args.y_col is None:
        if args.kind is None:
            args.kind = DEFAULT_KIND_1D
        elif args.kind not in KINDS['1D']:
            error(f"Invalid 1D kind ({args.kind}). Options: {', '.join(sorted(KINDS['1D']))}")
        g = displot(data=df, x=args.x_col, hue=args.g_col, kind=args.kind)

    # 2D plot
    else:
        is_x_numeric = is_numeric_dtype(df[args.x_col])
        is_y_numeric = is_numeric_dtype(df[args.y_col])
        if is_x_numeric and is_y_numeric: # 2D numeric
            if args.kind is None:
                args.kind = DEFAULT_KIND_2D_NUM
            elif args.kind not in KINDS['2D_num']:
                error(f"Invalid 2D numeric kind ({args.kind}). Options: {', '.join(sorted(KINDS['2D_num']))}")
            if args.kind == 'kde':
                plot_func = displot
            else:
                plot_func = relplot
        else: # 2D categorical
            if args.kind is None:
                args.kind = DEFAULT_KIND_2D_CAT
            elif args.kind not in KINDS['2D_cat']:
                error(f"Invalid 2D categoric kind ({args.kind}). Options: {', '.join(sorted(KINDS['2D_cat']))}")
            plot_func = catplot
        g = plot_func(data=df, x=args.x_col, y=args.y_col, hue=args.g_col, kind=args.kind)

    # update aesthetics, show, and save plot (if applicable)
    g.figure.suptitle(args.title)
    g.set(xlabel=args.x_label, ylabel=args.y_label, xlim=(args.x_min, args.x_max), ylim=(args.y_min, args.y_max))
    plt.show()
    if args.output is not None:
        g.savefig(args.output, bbox_inches='tight')

# run tool
if __name__ == '__main__':
    main()
