#!/usr/bin/env python3
"""
Robust Kaggle Output Downloader with Retries & Chunked Streaming.
"""
import os
import sys
import time
import zipfile
import io
import kaggle
from kaggle.api.kaggle_api_extended import KaggleApi

def download_results(username="mfarreladitya", slug="group-theory-axiom-discovery-engine", out_dir="./kaggle_cloud_artifacts"):
    os.makedirs(out_dir, exist_ok=True)
    api = KaggleApi()
    api.authenticate()

    kernel_ref = f"{username}/{slug}"
    print(f"📡 Checking status of {kernel_ref}...")
    status = api.kernels_status(kernel_ref)
    print(f"   Status: {getattr(status, 'status', status)} (Failure: {getattr(status, 'failure_message', None)})")

    print(f"📥 Downloading outputs to {out_dir}...")
    max_retries = 5
    for attempt in range(1, max_retries + 1):
        try:
            print(f"   Attempt {attempt}/{max_retries}...")
            api.kernels_output_cli(kernel_ref, path=out_dir, force=True)
            print("✅ Download completed successfully!")
            return True
        except Exception as e:
            print(f"   ⚠️ Attempt {attempt} encountered network hiccup: {e}")
            time.sleep(2 * attempt)

    print("❌ Failed after max retries.")
    return False

if __name__ == "__main__":
    download_results()
