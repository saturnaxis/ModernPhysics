import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_ext'))
from etamu_reading_metadata import classify, audit, estimate_minutes, revision_date, estimates, render_metadata

class ReadingTests(unittest.TestCase):
    def classify(self, source):
        return classify({'cells':[{'cell_type':'markdown','source':source}]})

    def test_nested(self):
        result = self.classify('Main prose\n`````{exercise}\nExample text\n````{dropdown} Show worked solution\nSolution prose\n```python\nprint("ignored")\n```\n````\n`````\nMore prose')
        self.assertEqual(result['counts']['conceptual'], 4)
        self.assertEqual(result['counts']['examples'], 4)
        self.assertEqual(result['counts']['code_lines'], 1)
        self.assertFalse(result['diagnostics'])

    def test_exclusions(self):
        result = self.classify('Main prose\n````{admonition} Checkpoint\nQuestion text\n```{dropdown} Answer\nAnswer text\n```\n````\n$$\nignored math\n$$\n```{youtube} id\n```\n## In-Class Problems\nAssignment text\n## **Reference**: notes\nReference text')
        for key, value in [('conceptual',2),('checkpoints',4),('assignments',2),('reference',2),('media_blocks',1)]:
            self.assertEqual(result['counts'][key],value)

    def test_legacy(self):
        result = self.classify('`````{exercise}\nExample text\n````{dropdown} Solution\n```python\nprint(1)\n````\n`````\nMain prose')
        self.assertEqual(result['counts']['conceptual'],2)
        self.assertEqual(result['counts']['code_lines'],1)
        self.assertTrue(result['diagnostics'])

    def test_active_chapters(self):
        from etamu_reading_metadata import EXAMPLE_BASELINE
        result = audit(Path(__file__).resolve().parents[1])
        self.assertEqual(len(result), 12)
        self.assertEqual(tuple(e['counts']['example_count'] for e in result.values()), EXAMPLE_BASELINE)
        for path, entry in result.items():
            self.assertFalse(entry['diagnostics'], path)

    def test_estimation(self):
        for words, rate, expected in [(0,150,0),(750,150,5),(751,150,10),(4739,150,35),(5119,120,45)]:
            self.assertEqual(estimate_minutes(words,rate),expected)
        self.assertEqual(estimate_minutes(301,100,1),4)
        for rate in (0,-1,float('nan'),float('inf')):
            with self.assertRaises(ValueError): estimate_minutes(10,rate)
        with self.assertRaises(ValueError): estimate_minutes(-1,150)
        with self.assertRaises(ValueError): estimate_minutes(10,150,0)

    def test_dates(self):
        self.assertIsNone(revision_date('unknown',{}))
        self.assertEqual(revision_date('chapter',{'chapter':'2026-12-23'}),'2026-12-23')
        with self.assertRaises(ValueError): revision_date('chapter',{'chapter':'2026-02-30'})
        with self.assertRaises(ValueError): revision_date('chapter',{'chapter':'today'})

    def test_nested_exclusion(self):
        result = self.classify('````{admonition} Checkpoint\n```{exercise}\nExcluded words\n```\n````\nMain prose')
        self.assertEqual(result['counts']['examples'],0)
        self.assertEqual(result['counts']['checkpoints'],2)
        self.assertEqual(result['counts']['conceptual'],2)

    def test_estimates_all(self):
        root = Path(__file__).resolve().parents[1]
        a = estimates(root)
        self.assertEqual(a, estimates(root))
        self.assertEqual(len(a),12)
        self.assertEqual(a['Chapter_4/structure-of-the-atom.ipynb']['estimate']['revision_date'],'2026-12-29')



class ReadingPresentationTests(unittest.TestCase):
    def test_known_chapter(self):
        entry = {'counts': {'example_count': 13}, 'estimate': {'conceptual_minutes': 35, 'example_minutes': 45, 'revision_date': '2026-12-23'}}
        html = render_metadata(entry)
        for value in ('~35 min', '~45 min', '13 examples to study', 'datetime="2026-12-23"', 'Required conceptual reading', 'aria-hidden="true"'):
            self.assertIn(value, html)

    def test_empty_and_unknown_date(self):
        html = render_metadata({'counts': {'example_count': 0}, 'estimate': {'conceptual_minutes': 0, 'example_minutes': 0}})
        self.assertIn('No worked examples', html)
        self.assertNotIn('<time', html)
        self.assertNotIn('~0 min', html)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            render_metadata({'counts': {'example_count': -1}, 'estimate': {'conceptual_minutes': 5, 'example_minutes': 5}})


class IntegrationTests(unittest.TestCase):
    def test_scope_and_native_metadata(self):
        root = Path(__file__).resolve().parents[1]
        for path in audit(root):
            self.assertTrue(path.startswith('Chapter'))
            self.assertEqual((root/path).read_text().count('wordcount-minutes'), int(path.split('/')[0] in {'Chapter_1', 'Chapter_2', 'Chapter_3'}))
        self.assertEqual(len(audit(root)), 12)

    def test_comparison(self):
        from etamu_reading_metadata import comparison
        source = list(audit(Path(__file__).resolve().parents[1]).values())[0]['counts']
        parsed = dict(source, conceptual=source['conceptual']+1)
        self.assertEqual(comparison(source, parsed)['conceptual']['delta'], 1)

    def test_parsed_fixture(self):
        try:
            from docutils import nodes
        except ImportError:
            self.skipTest('approved build dependencies unavailable')
        from etamu_reading_metadata import parsed_inventory
        tree = nodes.container()
        tree += nodes.paragraph('', 'Main prose')
        exercise = nodes.container(classes=['exercise'])
        exercise += nodes.paragraph('', 'Example prose')
        exercise += nodes.literal_block('', 'excluded code')
        tree += exercise
        result = parsed_inventory(tree)
        self.assertEqual((result['conceptual'], result['examples'], result['example_count']), (2,2,1))


class RegistryReliabilityTests(unittest.TestCase):
    def test_missing_registry_estimates(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as tmp, patch('etamu_reading_metadata.audit', return_value={'Chapter_2/special-theory-of-relativity.ipynb': {'counts': {'conceptual': 4739, 'examples': 5119}}}):
            result = estimates(tmp)['Chapter_2/special-theory-of-relativity.ipynb']['estimate']
            self.assertEqual(result, {'conceptual_minutes': 35, 'example_minutes': 45, 'revision_date': None})

    def test_malformed_registry(self):
        from tempfile import TemporaryDirectory
        from etamu_reading_metadata import load_revision_registry
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'Design/chapter-revision-dates.json'
            path.parent.mkdir()
            for raw in ('{', '[]', 'null', '{"unknown": null}', '{"chapter": 42}', '{"chapter": "2026-02-30"}', '{"chapter": null, "chapter": null}'):
                with self.subTest(raw=raw):
                    path.write_text(raw)
                    with self.assertRaisesRegex(ValueError, 'Invalid revision registry'):
                        load_revision_registry(tmp, ['chapter'])
            path.write_text('{"chapter": null}')
            self.assertEqual(load_revision_registry(tmp, ['chapter']), {'chapter': None})


class SemanticTests(unittest.TestCase):
    def test_reference_heading(self):
        from etamu_reading_metadata import REFERENCE_HEADING
        for title in ('Reference: Vector Algebra', 'Supplemental Review', 'Reference'):
            self.assertTrue(REFERENCE_HEADING.match(title))
        for title in ('Reference Frames', 'Reference frame transformations'):
            self.assertFalse(REFERENCE_HEADING.match(title))

    def test_media_markup(self):
        from etamu_reading_metadata import media_evidence
        from unittest.mock import Mock
        node = Mock(tagname='raw'); node.get.return_value = []
        node.astext.return_value = '<div><iframe src="example"></iframe></div>'
        self.assertTrue(media_evidence(node))
        node.astext.return_value = '<img src="figure.png">'
        self.assertFalse(media_evidence(node))

    def test_parsed_semantics(self):
        try:
            from docutils import nodes
        except ImportError:
            self.skipTest('approved build dependencies unavailable')
        from etamu_reading_metadata import parsed_inventory
        tree = nodes.container()
        section = nodes.section(); section += nodes.title('', 'Reference Frames')
        section += nodes.paragraph('', 'Required physics')
        media = nodes.admonition(); media += nodes.title('', 'Dot Physics')
        media += nodes.raw('', '<iframe></iframe>', format='html')
        media += nodes.paragraph('', 'Optional viewing')
        section += media
        figure = nodes.figure(); figure += nodes.caption('', 'Instructional caption'); section += figure
        tree += section
        ref = nodes.section(); ref += nodes.title('', 'Reference: Algebra'); ref += nodes.paragraph('', 'Optional reference'); tree += ref
        evidence = []; result = parsed_inventory(tree, evidence)
        self.assertEqual((result['conceptual'], result['multimedia'], result['reference']), (4, 2, 2))
        self.assertEqual(sum(e['words'] for e in evidence if e['category']=='conceptual'), 4)

    def test_mixed_instructional_media(self):
        try:
            from docutils import nodes
        except ImportError:
            self.skipTest('approved build dependencies unavailable')
        from etamu_reading_metadata import parsed_inventory
        tree = nodes.container()
        exercise = nodes.admonition(classes=['exercise'])
        exercise += nodes.paragraph('', 'Problem and solution')
        figure = nodes.figure(); figure += nodes.caption('', 'Instructional caption'); exercise += figure
        video = nodes.admonition(); video += nodes.title('', 'The Organic Chemistry Tutor'); video += nodes.raw('', '<iframe></iframe>', format='html'); exercise += video
        tree += exercise
        mixed = nodes.admonition(); mixed += nodes.title('', 'First-order Separable Differentiable Equation')
        mixed += nodes.paragraph('', 'Required mathematical explanation')
        mixed += nodes.math_block('', 'x=1')
        mixed += nodes.paragraph('', 'The Organic Chemistry Tutor')
        mixed += nodes.raw('', '<iframe></iframe>', format='html'); tree += mixed
        provider = nodes.admonition(); provider += nodes.title('', 'Flipping Physics'); provider += nodes.paragraph('', 'Optional video description'); tree += provider
        result = parsed_inventory(tree)
        self.assertEqual((result['example_count'], result['examples'], result['conceptual'], result['multimedia']), (1, 5, 3, 7))

class PublicationTests(unittest.TestCase):
    def test_parsed_entry(self):
        from etamu_reading_metadata import parsed_entry
        entry = parsed_entry('Chapter_2/special-theory-of-relativity.ipynb', {'conceptual': 4730, 'examples': 5074, 'example_count': 8}, {})
        self.assertEqual(entry['estimate'], {'conceptual_minutes': 35, 'example_minutes': 45, 'revision_date': None})
        with self.assertRaises(ValueError):
            parsed_entry('Chapter_2/special-theory-of-relativity.ipynb', {'example_count': 7}, {})

    def test_replace_native(self):
        try:
            from docutils import nodes
        except ImportError:
            self.skipTest('approved build dependencies unavailable')
        from etamu_reading_metadata import parsed_entry, replace_native_metadata
        tree = nodes.container()
        tree += nodes.paragraph('', 'Dec 23, 2026 | 11057 words | 74 min read')
        tree += nodes.paragraph('', 'Instructional prose')
        entry = parsed_entry('Chapter_2/special-theory-of-relativity.ipynb', {'conceptual': 4730, 'examples': 5074, 'example_count': 8}, {})
        replace_native_metadata(tree, entry, True)
        self.assertIsInstance(tree[0], nodes.raw)
        self.assertEqual(tree[1].astext(), 'Instructional prose')
        with self.assertRaises(ValueError): replace_native_metadata(tree, entry, True)


class InteractiveClassificationTests(unittest.TestCase):
    def test_caption_and_explicit_explore(self):
        source = '''``````{etamu-tab-figure}
:label: sample
:caption: Instructional caption

`````{tab-set}
````{tab-item} Interactive
```{admonition} Explore
:class: tip etamu-explore

Optional prompt
```
````
`````
``````
```{admonition} Explore
:class: etamu-explore

Standalone prompt
[Open activity](activity.html)
```
Required prose'''
        result = classify({'cells':[{'cell_type':'markdown','source':source}]})
        self.assertEqual(result['counts']['conceptual'],4)
        self.assertEqual(result['counts']['multimedia'],6)
        self.assertEqual(result['counts']['media_blocks'],2)
        self.assertFalse(result['diagnostics'])

    def test_caption_inherits_example(self):
        source = '````{exercise}\n```{etamu-tab-figure}\n:label: example\n:caption: Example caption\n```\n````'
        result = classify({'cells':[{'cell_type':'markdown','source':source}]})
        self.assertEqual(result['counts']['examples'],2)
        self.assertEqual(result['counts']['example_count'],1)

    def test_parsed_explore_and_caption(self):
        try:
            from docutils import nodes
        except ImportError:
            self.skipTest('approved build dependencies unavailable')
        from etamu_reading_metadata import parsed_inventory
        tree = nodes.container()
        figure = nodes.figure(); figure += nodes.caption('', 'Instructional caption')
        explore = nodes.admonition(classes=['etamu-explore']); explore += nodes.title('', 'Explore')
        explore += nodes.paragraph('', 'Optional prompt'); figure += explore; tree += figure
        result = parsed_inventory(tree)
        self.assertEqual((result['conceptual'],result['multimedia']), (2,2))

class ModernPhysicsTests(unittest.TestCase):
    def test_hidden_legacy_and_visible_example(self):
        visible = {'cell_type': 'markdown', 'source': '```{admonition} Example Problem\n:class: etamu-exercise\n\nProblem text\n```'}
        hidden = {'cell_type': 'markdown', 'metadata': {'tags': ['remove-cell']}, 'source': '```{exercise}\nOld problem\n```'}
        counts = classify({'cells': [visible, hidden]})['counts']
        self.assertEqual((counts['example_count'], counts['examples']), (1, 2))

    def test_title_insertion(self):
        from docutils import nodes
        from etamu_reading_metadata import replace_native_metadata
        section = nodes.section()
        section += nodes.title('', 'Chapter title')
        section += nodes.paragraph('', 'Existing prose')
        entry = {'counts': {'example_count': 0}, 'estimate': {'conceptual_minutes': 0, 'example_minutes': 0}}
        replace_native_metadata(section, entry, False)
        self.assertIsInstance(section[1], nodes.raw)
        self.assertEqual(section[2].astext(), 'Existing prose')

if __name__ == '__main__': unittest.main()
