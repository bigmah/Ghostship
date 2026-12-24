#!/bin/bash
# usage: cc.sh file.c out.o
cd "$(dirname "$0")"
eval cc $(cat flags.txt) -w -O2 -c "$1" -o "$2"
