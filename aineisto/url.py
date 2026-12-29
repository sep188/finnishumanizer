"""Hae FineWeb-2:n suomenkielisten osien osoitteet ja päiväykset (ennen 1.1.2023) ilman tekstejä. Aja työkansiossa."""

import sys, subprocess, duckdb, time
from concurrent.futures import ThreadPoolExecutor

U = "https://huggingface.co/datasets/HuggingFaceFW/fineweb-2/resolve/main/data/fin_Latn/train/"


def cdn(n):
    return subprocess.run(["curl", "-sIL", "-o", "/dev/null", "-w", "%{url_effective}", U + n + ".parquet"], capture_output=True, text=True).stdout


def f(n):
    t = time.time()
    c = duckdb.connect()
    c.execute("load httpfs; set threads=16; set http_timeout=60000; set memory_limit='1GB'; set allow_asterisks_in_http_paths=true")
    c.execute(
        f"copy (select file_row_number as rivi,url,date[1:10] as pvm,language_score as ls,minhash_cluster_size as mh from read_parquet('{cdn(n)}',file_row_number=true) where date<'2023' and language_score>0.98) to 'url/{n}.parquet'"
    )
    return n, round(time.time() - t)


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(f, sys.argv[1:]):
            print(*r, flush=True)
