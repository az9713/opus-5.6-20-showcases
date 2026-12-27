#!/bin/bash
# ./cmp.sh out.jpg ref.jpg img... : graded stills with a reference, 2 columns
O=$1; R=$2; shift 2; G=(); for f in "$@"; do g=${f%.png}.g.jpg; SIG=4 ./post.sh $f $g; G+=($g); done; python sheet.py $O 2 ${W:-960} "${G[@]}" $R
