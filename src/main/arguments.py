import argparse

def parse_args(ids=None):
    """
    Parse CLI arguments for ids.txt-only mode.

    Args:
        ids: List of integer group IDs loaded from ids.txt by main.py.
             When provided, --range and --cut-off are ignored entirely.
    """
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-w", "--workers",
        default=8,
        type=int,
        help="Number of worker processes (default: 8)",
        metavar="<num>")

    parser.add_argument(
        "-t", "--threads",
        default=50,
        type=int,
        help="Number of threads per worker (default: 50)",
        metavar="<num>")

    parser.add_argument(
        "-p", "--proxy-file",
        required=False,                          # no longer required — main.py handles proxies
        type=argparse.FileType("r", errors="ignore"),
        help="File containing HTTP proxies (optional — main.py auto-loads proxies.txt)",
        metavar="<file>")

    parser.add_argument(
        "-u", "--webhook-url",
        type=str,
        help="Discord webhook URL for found-group notifications",
        metavar="<url>")

    parser.add_argument(
        "-C", "--chunk-size",
        default=100,
        type=int,
        help="Group IDs per batch request (default: 100)",
        metavar="<num>")

    parser.add_argument(
        "-T", "--timeout",
        default=5.0,
        type=float,
        help="Connection/response timeout in seconds (default: 5.0)",
        metavar="<float>")

    args = parser.parse_args()

    # --- Inject ids.txt data ---
    # Convert the flat ID list into a single (min, max+1) range tuple so the
    # existing controller/worker/scanner pipeline works without any changes.
    # The scanner will only ever see IDs that exist in ids.txt because
    # group_scanner.py filters out IDs missing from the batch response.
    if ids:
        args.range = [(min(ids), max(ids) + 1)]
        args.cut_off = max(ids) + 1   # keep all IDs in queue (never prune as "missing")
        args._ids_list = ids          # stash full list for group_scanner override
    else:
        args.range = []
        args.cut_off = 0
        args._ids_list = []

    return args