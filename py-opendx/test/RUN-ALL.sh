#!/bin/sh
for test in *.py
do
    echo 
    echo "******************************"
    echo "Running $test"
    echo
    python $test
done
