#!/bin/sh
# Reproduces the original bug on commit 89f1f5c: repeated wrong letter costs a life each time.
printf "technology\nz\nz\nz\n/quit\n" | python main.py
