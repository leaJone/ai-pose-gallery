# -*- coding: utf-8 -*-
"""下载并本地化外链二次元服装素材（CharaDB 440 套 + ギア动漫 1,320 套）。

用法（在仓库根目录）: python3 scripts/localize_external_costumes.py

说明:
- costume-anime-zh.json: 下载 `缩略图` -> thumbs/costume-anime/<name>, `预览图`/`原图` -> img/costume-anime/<name>
- costume-gia-anime-zh.json: 下载 `缩略图` -> thumbs/costume-gia-anime/<name>, `预览图` (webp) -> img/costume-gia-anime/<name>，
  并把 `预览图` 与 `原图` 均改写为该本地高清 WebP 路径
- 改写前自动备份原始 JSON 到 backups/
- 保留 `来源地址` 字段不变
"""
import concurrent.futures
import json
import os
import shutil
import sys
import threading
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP_DIR = os.path.join(ROOT, "backups")
WORKERS = int(os.environ.get("WORKERS", "32"))
TIMEOUT = 25
MAX_RETRIES = 4
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

JPEG = b"\xff\xd8\xff"
PNG = b"\x89PNG\r\n\x1a\n"
WEBP = b"RIFF"


def is_valid_image_bytes(data: bytes, ext: str) -> bool:
    if len(data) < 256:
        return False
    ext = ext.lower()
    if ext in (".jpg", ".jpeg"):
        return data.startswith(JPEG)
    if ext == ".png":
        return data.startswith(PNG)
    if ext == ".webp":
        return data.startswith(WEBP) and data[8:12] == b"WEBP"
    return len(data) >= 256


def is_valid_file(path: str) -> bool:
    if not os.path.exists(path):
        return False
    try:
        size = os.path.getsize(path)
        if size < 256:
            return False
        ext = os.path.splitext(path)[1].lower()
        with open(path, "rb") as f:
            head = f.read(16)
        if ext in (".jpg", ".jpeg"):
            return head.startswith(JPEG)
        if ext == ".png":
            return head.startswith(PNG)
        if ext == ".webp":
            return head.startswith(WEBP) and head[8:12] == b"WEBP"
        return True
    except OSError:
        return False


def filename_from_url(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    return os.path.basename(urllib.parse.unquote(parsed.path))


def download_one(url: str, dest: str) -> tuple[bool, str]:
    if is_valid_file(dest):
        return True, "cached"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    ext = os.path.splitext(dest)[1].lower()
    tmp = f"{dest}.part"
    last_err = ""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status}")
                data = resp.read()
            if not is_valid_image_bytes(data, ext):
                raise RuntimeError(f"Invalid image header/size ({len(data)} bytes)")
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, dest)
            return True, "downloaded"
        except Exception as e:
            last_err = str(e)
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            if attempt < MAX_RETRIES:
                time.sleep(0.5 * attempt)
    return False, f"{url} -> {dest}: {last_err}"


def backup_json(src_path: str) -> None:
    os.makedirs(BACKUP_DIR, exist_ok=True)
    dst_path = os.path.join(BACKUP_DIR, os.path.basename(src_path))
    if not os.path.exists(dst_path):
        shutil.copy2(src_path, dst_path)
        print(f"已备份: {os.path.relpath(dst_path, ROOT)}")
    else:
        print(f"备份已存在（保留原始备份）: {os.path.relpath(dst_path, ROOT)}")


def load_source_json(json_name: str) -> list[dict]:
    # 若已有备份，则从备份读取原始外链 URL，支持重复安全运行（断点续传/重跑）
    backup_path = os.path.join(BACKUP_DIR, json_name)
    live_path = os.path.join(ROOT, "data", json_name)
    backup_json(live_path)
    src = backup_path if os.path.exists(backup_path) else live_path
    with open(src, encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    datasets = [
        ("costume-anime-zh.json", "costume-anime", "same"),
        ("costume-gia-anime-zh.json", "costume-gia-anime", "preview_webp"),
    ]

    tasks: dict[tuple[str, str], None] = {}
    prepared: list[tuple[str, list[dict]]] = []

    for json_name, subdir, mode in datasets:
        items = load_source_json(json_name)
        updated_items = []
        for item in items:
            row = dict(item)
            thumb_url = row.get("缩略图", "")
            preview_url = row.get("预览图", "")
            orig_url = row.get("原图", "")

            if thumb_url.startswith(("http://", "https://")):
                thumb_rel = f"thumbs/{subdir}/{filename_from_url(thumb_url)}"
                tasks[(thumb_url, os.path.join(ROOT, thumb_rel))] = None
                row["缩略图"] = thumb_rel

            if mode == "same":
                img_url = orig_url or preview_url
                if img_url.startswith(("http://", "https://")):
                    img_rel = f"img/{subdir}/{filename_from_url(img_url)}"
                    tasks[(img_url, os.path.join(ROOT, img_rel))] = None
                    row["预览图"] = img_rel
                    row["原图"] = img_rel
            elif mode == "preview_webp":
                img_url = preview_url or orig_url
                if img_url.startswith(("http://", "https://")):
                    img_rel = f"img/{subdir}/{filename_from_url(img_url)}"
                    tasks[(img_url, os.path.join(ROOT, img_rel))] = None
                    row["预览图"] = img_rel
                    row["原图"] = img_rel
            updated_items.append(row)
        prepared.append((json_name, updated_items))

    task_list = list(tasks.keys())
    total = len(task_list)
    print(f"计划处理素材文件: {total} 张（并发 {WORKERS}）")

    lock = threading.Lock()
    done = 0
    cached = 0
    downloaded = 0
    failed: list[str] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futures = [ex.submit(download_one, url, dest) for url, dest in task_list]
        for fut in concurrent.futures.as_completed(futures):
            ok, msg = fut.result()
            with lock:
                done += 1
                if ok:
                    if msg == "cached":
                        cached += 1
                    else:
                        downloaded += 1
                else:
                    failed.append(msg)
                if done % 250 == 0 or done == total:
                    print(
                        f"进度: {done}/{total} | 新下载: {downloaded} | 缓存跳过: {cached} | 失败: {len(failed)}",
                        flush=True,
                    )

    if failed:
        fail_log = os.path.join(ROOT, "download_failed.txt")
        with open(fail_log, "w", encoding="utf-8") as f:
            f.write("\n".join(failed) + "\n")
        print(f"存在 {len(failed)} 个失败项，详见 {fail_log}")
        for line in failed[:15]:
            print("  FAIL:", line)
        return 1

    # 仅在全部素材下载并校验通过后覆盖写回 JSON
    for json_name, updated_items in prepared:
        out_path = os.path.join(ROOT, "data", json_name)
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(updated_items, f, ensure_ascii=False, indent=2)
        print(f"已更新索引为本地路径: data/{json_name} ({len(updated_items)} 条)")

    print("完成！全部外链二次元服装素材已 100% 本地化。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
