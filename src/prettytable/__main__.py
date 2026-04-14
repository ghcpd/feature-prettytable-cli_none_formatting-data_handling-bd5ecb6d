from __future__ import annotations

import argparse
import sys

from prettytable import PrettyTable, TableStyle, from_csv, from_json
from prettytable.colortable import ColorTable, Theme, Themes

FIELD_NAMES = ["City name", "Area", "Population", "Annual Rainfall"]
ROWS = [
    ["Adelaide", 1295, 1158259, 600.5],
    ["Brisbane", 5905, 1857594, 1146.4],
    ["Darwin", 112, 120900, 1714.7],
    ["Hobart", 1357, 205556, 619.5],
    ["Melbourne", 1566, 3806092, 646.9],
    ["Perth", 5386, 1554769, 869.4],
    ["Sydney", 2058, 4336374, 1214.8],
]

STYLE_MAP: dict[str, TableStyle] = {
    "default": TableStyle.DEFAULT,
    "msword": TableStyle.MSWORD_FRIENDLY,
    "columns": TableStyle.PLAIN_COLUMNS,
    "markdown": TableStyle.MARKDOWN,
    "orgmode": TableStyle.ORGMODE,
    "double": TableStyle.DOUBLE_BORDER,
    "single": TableStyle.SINGLE_BORDER,
    "rst": TableStyle.RST,
    "random": TableStyle.RANDOM,
}

OUTPUT_FORMATS = ("text", "html", "json", "csv", "latex", "mediawiki", "rst")


def create_demo_table() -> PrettyTable:
    """Create the built-in demo table with Australian city data."""
    table = PrettyTable()
    table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            table.add_row(row, divider=True)
        else:
            table.add_row(row)
    return table


def read_table_from_input(
    source, input_format: str = "csv", auto_align: bool = False
) -> PrettyTable:
    """Read a table from a file-like object.

    Arguments:

    source - file-like object to read from
    input_format - format of input data ("csv" or "json")
    auto_align - automatically align columns based on data types
    """
    if input_format == "csv":
        return from_csv(source, auto_align=auto_align)
    elif input_format == "json":
        return from_json(source.read(), auto_align=auto_align)
    else:
        msg = f"Unsupported input format: {input_format}"
        raise ValueError(msg)


def format_output(table: PrettyTable, out_format: str, **kwargs) -> str:
    """Format table output in the specified format.

    Arguments:

    table - PrettyTable instance to format
    out_format - output format string (text, html, json, csv, latex, mediawiki, rst)
    kwargs - additional formatting options passed to the formatter
    """
    return table.get_formatted_string(out_format, **kwargs)


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the prettytable CLI."""
    parser = argparse.ArgumentParser(
        prog="prettytable",
        description="Format and display tables from the command line.",
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        type=argparse.FileType("r"),
        default=None,
        help="Input file (CSV or JSON). Omit for demo table.",
    )
    parser.add_argument(
        "--input-format",
        choices=["csv", "json"],
        default="csv",
        help="Format of input data (default: csv).",
    )
    parser.add_argument(
        "--format",
        "-f",
        dest="output_format",
        choices=OUTPUT_FORMATS,
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--style",
        "-s",
        choices=list(STYLE_MAP.keys()),
        default=None,
        help="Table style to apply.",
    )
    parser.add_argument(
        "--fields",
        nargs="+",
        default=None,
        help="List of field names to display.",
    )
    parser.add_argument(
        "--sort-by",
        default=None,
        help="Field name to sort by.",
    )
    parser.add_argument(
        "--reverse-sort",
        action="store_true",
        default=False,
        help="Sort in descending order.",
    )
    parser.add_argument(
        "--no-header",
        action="store_true",
        default=False,
        help="Hide the header row.",
    )
    parser.add_argument(
        "--align",
        choices=["l", "c", "r"],
        default=None,
        help="Default alignment for all columns.",
    )
    parser.add_argument(
        "--auto-align",
        action="store_true",
        default=False,
        help="Automatically align columns based on data types "
        "(right for numbers, left for text).",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        default=False,
        help="Display column statistics for numeric fields.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        default=False,
        help="Show demo output with all styles and themes.",
    )
    return parser


def display_statistics(table: PrettyTable) -> None:
    """Display summary statistics for numeric columns of a table.

    Arguments:

    table - PrettyTable instance to compute statistics for
    """
    stats = table.get_statistics()
    if not stats:
        print("No numeric columns found for statistics.")
        return

    stats_table = PrettyTable()
    stats_table.field_names = ["Field", "Count", "Sum", "Mean", "Min", "Max"]
    stats_table.align = "r"
    stats_table.align["Field"] = "l"

    for field, field_stats in stats.items():
        mean_val = field_stats["mean"]
        stats_table.add_row([
            field,
            field_stats["count"],
            field_stats["sum"],
            f"{mean_val:.2f}" if isinstance(mean_val, float) else mean_val,
            field_stats["min"],
            field_stats["max"],
        ])

    print("Column Statistics:")
    print(stats_table)


def run_demo() -> None:
    """Run the demo showing all table styles and color themes."""
    table = create_demo_table()

    for style in TableStyle:
        print("PrettyTable style:", style.name)
        print()
        table.set_style(style)
        print(table)
        print()

    # Show column statistics for demo data
    table.set_style(TableStyle.DEFAULT)
    display_statistics(table)
    print()

    color_table = ColorTable()
    color_table.field_names = FIELD_NAMES
    for row in ROWS:
        if row[0] == "Hobart":
            color_table.add_row(row, divider=True)
        else:
            color_table.add_row(row)

    for name, theme in vars(Themes).items():
        if isinstance(theme, Theme):
            print("ColorTable theme:", name)
            print()
            color_table.theme = theme
            print(color_table)
            print()


def main(args: list[str] | None = None) -> None:
    """Main entry point for the prettytable CLI.

    Arguments:

    args - command line arguments (defaults to sys.argv[1:])
    """
    parser = build_parser()
    parsed = parser.parse_args(args)

    if parsed.demo or (parsed.input_file is None and sys.stdin.isatty()):
        run_demo()
        return

    # Read table from input
    source = parsed.input_file or sys.stdin
    table = read_table_from_input(
        source, parsed.input_format, auto_align=parsed.auto_align
    )

    # Apply style
    if parsed.style:
        table.set_style(STYLE_MAP[parsed.style])

    # Build output kwargs
    kwargs: dict[str, object] = {}
    if parsed.fields:
        kwargs["fields"] = parsed.fields
    if parsed.sort_by:
        kwargs["sortby"] = parsed.sort_by
    if parsed.reverse_sort:
        kwargs["reversesort"] = True
    if parsed.no_header:
        kwargs["header"] = False
    if parsed.align:
        table.align = parsed.align

    # Format and print
    output = format_output(table, parsed.output_format, **kwargs)
    print(output)

    # Show statistics if requested
    if parsed.stats:
        print()
        display_statistics(table)


if __name__ == "__main__":
    main()
