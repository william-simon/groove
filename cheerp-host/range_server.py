#!/usr/bin/env python3
"""Small static server with byte-range support for local CheerpJ testing."""

from __future__ import annotations

import argparse
import os
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class RangeRequestHandler(SimpleHTTPRequestHandler):
    """Serve files with enough Range support for CheerpJ jar loading."""

    def send_head(self):
        path = self.translate_path(self.path)
        if os.path.isdir(path):
            for index in ("index.html", "index.htm"):
                index_path = os.path.join(path, index)
                if os.path.exists(index_path):
                    path = index_path
                    break
            else:
                return self.list_directory(path)

        ctype = self.guess_type(path)
        try:
            file_obj = open(path, "rb")
        except OSError:
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return None

        file_size = os.fstat(file_obj.fileno()).st_size
        range_header = self.headers.get("Range")
        if not range_header:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-type", ctype)
            self.send_header("Content-Length", str(file_size))
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Last-Modified", self.date_time_string(os.path.getmtime(path)))
            self.end_headers()
            return file_obj

        byte_range = self.parse_range(range_header, file_size)
        if byte_range is None:
            file_obj.close()
            self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
            self.send_header("Content-Range", f"bytes */{file_size}")
            self.send_header("Accept-Ranges", "bytes")
            self.end_headers()
            return None

        start, end = byte_range
        self.range = byte_range
        file_obj.seek(start)
        self.send_response(HTTPStatus.PARTIAL_CONTENT)
        self.send_header("Content-type", ctype)
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Last-Modified", self.date_time_string(os.path.getmtime(path)))
        self.end_headers()
        return file_obj

    @staticmethod
    def parse_range(header: str, file_size: int) -> tuple[int, int] | None:
        unit, _, range_spec = header.partition("=")
        if unit.strip().lower() != "bytes" or "," in range_spec:
            return None

        start_text, _, end_text = range_spec.strip().partition("-")
        try:
            if start_text:
                start = int(start_text)
                end = int(end_text) if end_text else file_size - 1
            else:
                suffix_length = int(end_text)
                if suffix_length <= 0:
                    return None
                start = max(file_size - suffix_length, 0)
                end = file_size - 1
        except ValueError:
            return None

        if start < 0 or start >= file_size or end < start:
            return None
        return start, min(end, file_size - 1)

    def copyfile(self, source, outputfile):
        byte_range = getattr(self, "range", None)
        if byte_range is None:
            super().copyfile(source, outputfile)
            return

        start, end = byte_range
        remaining = end - start + 1
        while remaining:
            chunk = source.read(min(64 * 1024, remaining))
            if not chunk:
                break
            outputfile.write(chunk)
            remaining -= len(chunk)
        self.range = None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", default=os.getcwd())
    parser.add_argument("--bind", default="")
    parser.add_argument("port", nargs="?", type=int, default=8080)
    args = parser.parse_args()

    handler = lambda *handler_args, **handler_kwargs: RangeRequestHandler(
        *handler_args, directory=args.directory, **handler_kwargs
    )
    server = ThreadingHTTPServer((args.bind, args.port), handler)
    print(f"Serving HTTP on {args.bind or '0.0.0.0'} port {args.port} with Range support")
    server.serve_forever()


if __name__ == "__main__":
    main()
