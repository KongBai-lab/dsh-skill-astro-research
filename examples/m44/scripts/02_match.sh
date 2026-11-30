#!/bin/sh
# M44 匹配流水线（STILTS 先行）
set -e
cd "$(dirname "$0")/.."
stilts tmatch2 in1=data/m44_members.vot in2=data/m44_2mass.vot \
  matcher=sky values1='RA_ICRS DE_ICRS' values2='RAJ2000 DEJ2000' params=1 \
  join=1and2 out=data/m44_match.vot
stilts tcopy in=data/m44_match.vot out=products/m44_match.csv ofmt=csv
echo "match rows: $(python3 -c "from astropy.table import Table; print(len(Table.read('products/m44_match.csv')))")"
