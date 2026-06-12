from src.main.utils import parse_batch_response, make_http_socket, shutdown_socket
from orjson import loads as json_loads
from datetime import datetime, timezone
from time import time

GROUP_API = "groups.roblox.com"
GROUP_API_ADDR = (__import__("socket").gethostbyname(GROUP_API), 443)


def group_scanner(log_queue, count_queue, proxy_iter, timeout,
                  gid_ranges, gid_cutoff, gid_chunk_size, ids_list=None):

    # ── Build gid_list ────────────────────────────────────────────────────────
    if ids_list:
        gid_list = [str(gid).encode() for gid in ids_list]
    else:
        gid_list = [
            str(gid).encode()
            for gid_range in gid_ranges
            for gid in range(*gid_range)
        ]

    gid_list_len = len(gid_list)
    gid_list_idx = 0

    if not ids_list and gid_cutoff:
        gid_cutoff = str(gid_cutoff).encode()
    else:
        gid_cutoff = None

    # Track groups confirmed to have an owner at least once.
    # Groups never seen with an owner are checked immediately on first sight.
    gid_tracked = set()

    while gid_list_len >= gid_chunk_size:
        proxy_auth, proxy_addr = next(proxy_iter)
        try:
            sock = make_http_socket(
                GROUP_API_ADDR,
                timeout,
                proxy_addr,
                proxy_headers={"Proxy-Authorization": proxy_auth} if proxy_auth else {},
                hostname=GROUP_API)
        except Exception:
            continue

        while True:
            gid_chunk = [
                gid_list[(gid_list_idx + n) % gid_list_len]
                for n in range(1, gid_chunk_size + 1)
            ]
            gid_list_idx = (gid_list_idx + gid_chunk_size) % gid_list_len

            try:
                sock.send(
                    b"GET /v2/groups?groupIds=" + b",".join(gid_chunk) + b" HTTP/1.1\n"
                    b"Host:groups.roblox.com\n"
                    b"Accept-Encoding:deflate\n"
                    b"\n")

                resp = sock.recv(1048576)
                if not resp.startswith(b"HTTP/1.1 200"):
                    break

                resp = resp[resp.find(b"\r\n\r\n") + 4:]
                if resp == b"":
                    break

                while resp[-3:] != b"}]}":
                    chunk = sock.recv(1048576)
                    if not chunk:
                        break
                    resp += chunk

                owner_status = parse_batch_response(resp, gid_chunk_size)

                for gid in gid_chunk:
                    if gid not in owner_status:
                        # Group missing from response
                        if not ids_list and (not gid_cutoff or gid_cutoff > gid):
                            gid_list.remove(gid)
                            gid_list_len -= 1
                        continue

                    has_owner = owner_status[gid]

                    if has_owner:
                        # Has owner — mark as tracked, nothing to report
                        gid_tracked.add(gid)
                        continue

                    # No owner — check immediately regardless of whether
                    # we've seen it before. This catches:
                    #   1. Groups already ownerless before scan started
                    #   2. Groups that just lost their owner
                    check_group(sock, gid, log_queue, gid_list, gid_list_len, ids_list)

                count_queue.put((time(), gid_chunk_size))

            except KeyboardInterrupt:
                exit()

            except Exception:
                break

        shutdown_socket(sock)


def check_group(sock, gid, log_queue, gid_list, gid_list_len, ids_list):
    """
    Fetch full group details and report to log_queue if claimable.
    """
    try:
        sock.send(
            b"GET /v1/groups/" + gid + b" HTTP/1.1\n"
            b"Host:groups.roblox.com\n"
            b"\n")
        resp = sock.recv(1048576)

        if not resp.startswith(b"HTTP/1.1 200 OK"):
            return

        group_info = json_loads(resp[resp.find(b"\r\n\r\n") + 4:])

        if not group_info:
            return

        if (
            group_info.get("publicEntryAllowed") == False
            or "isLocked" in group_info
            or group_info.get("owner") is not None
        ):
            # Not claimable — prune in range mode, keep watching in ids.txt mode
            if not ids_list and gid in gid_list:
                gid_list.remove(gid)
            return

        # Claimable — report it
        log_queue.put((datetime.now(timezone.utc), group_info))

        # In range mode prune (it's done); ids.txt mode keeps watching
        if not ids_list and gid in gid_list:
            gid_list.remove(gid)

    except Exception:
        pass