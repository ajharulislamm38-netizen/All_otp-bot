#!/usr/bin/env bash
exit on error
set -o errexit

pip install -r requirements.txt

# ক্রোম ইনস্টল করার কমান্ড
# রেন্ডারে এটি অটোমেটিক না হলে বিল্ডপ্যাক লাগে।
