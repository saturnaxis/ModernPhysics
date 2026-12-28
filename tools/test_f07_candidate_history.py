"""Run unchanged candidate tests against the preserved preintegration notebook source."""
import unittest
from pathlib import Path
from unittest.mock import patch
import test_hydrogen_spectra as candidate

if __name__ == '__main__':
    root=candidate.ROOT
    notebook=root/'Chapter_4/structure-of-the-atom.ipynb'
    fixture=root/'Design/candidates/hydrogen/F07-preintegration-source.json'
    original=Path.read_text
    def read(path,*args,**kwargs):
        return original(fixture if path==notebook else path,*args,**kwargs)
    with patch.object(Path,'read_text',read):
        unittest.main(module=candidate)
