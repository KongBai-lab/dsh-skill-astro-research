#!/bin/sh
# NGC 188 匹配流水线（STILTS 先行）：tmatch2 + tcopy
# 质量筛选（Qflg/Cflg）由 02_analysis.py 用 Python 做（STILTS select 的字符串比较不可靠）
# 用法：sh scripts/02_match_filter.sh
set -e
cd "$(dirname "$0")/.."

stilts tmatch2 \
  in1=data/ngc188_members.vot in2=data/ngc188_2mass.vot \
  matcher=sky values1='RA_ICRS DE_ICRS' values2='RAJ2000 DEJ2000' \
  params=1 join=1and2 out=data/ngc188_match.vot

stilts tcopy in=data/ngc188_match.vot out=products/ngc188_match.csv ofmt=csv
echo "match rows: $(python3 -c "from astropy.table import Table; print(len(Table.read('products/ngc188_match.csv')))")"
