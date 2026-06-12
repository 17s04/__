from .workers import worker_func
from src.threads import log_notifier, stat_updater
from .utils import slice_list, slice_range, parse_proxy_string
from multiprocessing import Process, Queue
from threading import Thread

class Controller:
    def __init__(self, arguments):
        self.arguments = arguments
        self.workers = []
        self.proxies = []
        self.count_queue = Queue()
        self.log_queue = Queue()

        # Load proxies — prefer proxy_file arg, fall back to proxies.txt
        if self.arguments.proxy_file:
            self.load_proxies_from_file(self.arguments.proxy_file)
        else:
            self.load_proxies_from_path("proxies.txt")

        assert self.proxies, "[!] No proxies loaded. Add proxies to proxies.txt or use -p."

        self.start_stat_updater()
        self.start_log_notifier()
        self.start_workers()

    def load_proxies_from_file(self, fp):
        proxies = set()
        with fp:
            while (line := fp.readline()):
                try:
                    proxy = parse_proxy_string(line.rstrip())
                    proxies.add(proxy)
                except Exception:
                    pass
        self.proxies.extend(proxies)
        print(f"[*] {len(self.proxies):,} proxies loaded from proxy file")

    def load_proxies_from_path(self, path):
        proxies = set()
        try:
            with open(path, "r", errors="ignore") as fp:
                for line in fp:
                    try:
                        proxy = parse_proxy_string(line.rstrip())
                        proxies.add(proxy)
                    except Exception:
                        pass
        except FileNotFoundError:
            pass
        self.proxies.extend(proxies)
        print(f"[*] {len(self.proxies):,} proxies loaded from {path}")

    def start_log_notifier(self):
        thread = Thread(
            target=log_notifier,
            name="LogNotifier",
            daemon=True,
            args=(self.log_queue, self.arguments.webhook_url))
        thread.start()

    def start_stat_updater(self):
        thread = Thread(
            target=stat_updater,
            name="StatUpdater",
            daemon=True,
            args=(self.count_queue,))
        thread.start()

    def start_workers(self):
        ids_list = getattr(self.arguments, "_ids_list", [])

        for worker_num in range(self.arguments.workers):
            # Slice the ids_list evenly across workers
            per = max(1, len(ids_list) // self.arguments.workers)
            worker_ids = ids_list[per * worker_num : per * (worker_num + 1)]
            # Last worker gets any remainder
            if worker_num == self.arguments.workers - 1:
                worker_ids = ids_list[per * worker_num:]

            worker = Process(
                target=worker_func,
                name=f"Worker-{worker_num}",
                daemon=True,
                kwargs=dict(
                    thread_count=self.arguments.threads,
                    log_queue=self.log_queue,
                    count_queue=self.count_queue,
                    proxy_list=slice_list(self.proxies, worker_num, self.arguments.workers),
                    timeout=self.arguments.timeout,
                    gid_ranges=[],          # unused in ids.txt mode
                    gid_cutoff=None,        # unused in ids.txt mode
                    gid_chunk_size=self.arguments.chunk_size,
                    ids_list=worker_ids,    # each worker gets its slice of the IDs
                )
            )
            self.workers.append(worker)

        for worker in self.workers:
            worker.start()

    def join_workers(self):
        for worker in self.workers:
            worker.join()