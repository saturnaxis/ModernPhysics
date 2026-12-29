"""Generate a self-contained HTML candidate from the protected 1914 marker CSV."""
import argparse,csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CAND=ROOT/'Design/candidates/franck-hertz-interactive-v1.3.07.02'
TEMPLATE=ROOT/'tools/templates/franck_hertz_interactive.html'
def generate():
    with (ROOT/'tools/data/franck_hertz_curve3_pixels.csv').open(newline='') as f:
        data=[[(float(row['x_px'])-5)*15/608,(710-float(row['y_px']))*350/701] for row in csv.DictReader(f)]
    assert len(data)==29
    return TEMPLATE.read_text().replace('__HISTORICAL__',json.dumps(data,separators=(',',':')))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=CAND/'franck-hertz-interactive.html');a=p.parse_args()
    a.out.write_text(generate())
