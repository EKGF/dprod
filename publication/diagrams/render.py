"""Export the Fletcher figures with native SVG labels for HTML and PDF."""
import argparse
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUTS = {
    'model': ROOT / 'assets/DPROD.drawio.svg',
    'contracts': ROOT / 'assets/dprod-contracts-overview.svg',
    'concepts': ROOT / 'publication/project-site/assets/dprod-overview-model.svg',
}
SVG = '{http://www.w3.org/2000/svg}'
ET.register_namespace('', SVG[1:-1])


def render(name):
    source = HERE / f'{name}.typ'
    options = ['--input', 'native=yes']
    svg = ET.fromstring(subprocess.check_output(
        ['typst', 'compile', *options, '--format', 'svg', source, '-']))
    info, *labels = json.loads(subprocess.check_output([
        'typst', 'eval', *options, '--in', source, '--format', 'json',
        'query(metadata).map(it => it.value)',
    ]))

    # Remove the empty groups and invisible bounding boxes of hidden glyphs.
    for group in reversed(list(svg.iter())):
        for child in list(group):
            if (child.tag == SVG + 'g' and not len(child)) or (
                child.tag == SVG + 'path' and child.get('fill') == 'none'
                and 'stroke' not in child.attrib
            ):
                group.remove(child)

    svg.set('role', 'img')
    svg.set('aria-labelledby', 'title desc')
    for i, (tag, value) in enumerate([('title', info['title']), ('desc', info['description'])]):
        element = ET.Element(SVG + tag, id=tag)
        element.text = value
        svg.insert(i, element)

    text = ET.SubElement(svg, SVG + 'g', {'font-family': 'Arial, Liberation Sans, sans-serif'})
    for label in labels:
        element = ET.SubElement(text, SVG + 'text', {
            'x': f"{label['x']:.2f}", 'y': f"{label['y']:.2f}",
            'font-size': str(label['size']), 'fill': label['color'],
        })
        if label['bold']:
            element.set('font-weight', 'bold')
        element.text = label['s']
    ET.indent(svg)
    return ET.tostring(svg, encoding='unicode') + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail on stale diagrams')
    args = parser.parse_args()
    for name, path in OUTPUTS.items():
        result = render(name)
        if args.check:
            if result != path.read_text():
                raise SystemExit(f'Out of date: {path}')
        else:
            path.write_text(result)
