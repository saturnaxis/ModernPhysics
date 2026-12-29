"""Embed the accepted 1914 source CSV in a deterministic offline HTML candidate."""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAND = ROOT/'Design/candidates/moseley-interactive-v1.3.07.04'
DATA = ROOT/'tools/data/moseley_1914.csv'
TEMPLATE = CAND/'moseley-template.html'
HTML = CAND/'moseley-interactive.html'
SERIES = ('K-alpha','K-beta','L-alpha','L-beta','L-phi','L-gamma')

def observations():
    with DATA.open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    data = []
    for key in SERIES:
        family,line = key.split('-')
        for row in rows:
            wavelength = row[line+'_angstrom']
            if row['series'] == family and wavelength and (line != 'alpha' or row['alpha_status'] == 'measured'):
                # Preserve historical decimal text, including trailing zeros.
                data.append([key,int(row['Z']),row['element'],wavelength])
    assert len(data) == 92
    return data

def generate():
    template = TEMPLATE.read_text()
    assert template.count('__OBSERVATIONS__') == 1
    return template.replace('__OBSERVATIONS__',json.dumps(observations(),separators=(',',':')))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=HTML)
    parser.parse_args().out.write_text(generate())
