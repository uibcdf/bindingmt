"""Draw the TIMs area comparison from checked offline records."""

import argparse
import json
from pathlib import Path

from summarize_area_matches import check_separation, label, summarize


def figure(folder):
    panel = summarize(folder)
    separated = check_separation(folder)
    xml = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 548" width="1140" height="548" role="img" aria-labelledby="title desc">',
        '<title id="title">Interface area and reference contacts across three TIM homodimers</title>',
        '<desc id="desc">In the archived trials and relaxed models, the discordant group has smaller contact areas than the near group. Diamonds mark the six selected rigid separation controls.</desc>',
        '<rect width="100%" height="100%" fill="#fbfcfe"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#152d44" font-size="15">',
        '<defs>',
        '<circle id="near" r="5.5" fill="#006f69"/>',
        '<rect id="intermediate" x="-5" y="-5" width="10" height="10" fill="#a35c0a"/>',
        '<path id="discordant" d="M0 -6.5 L6 5 L-6 5 Z" fill="#345da8"/>',
        '<path id="separated" d="M0 -8 L8 0 L0 8 L-8 0 Z" stroke="#ac2356" stroke-width="2.2" fill="none"/>',
        '</defs>',
    ]

    def text(x, y, content, anchor='start', size=15, bold=False):
        weight = 700 if bold else 400
        xml.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{content}</text>'
        )

    def mark(x, y, shape, description):
        xml.append(
            f'<use href="#{shape}" x="{x:.2f}" y="{y:.2f}"><title>{description}</title></use>'
        )

    text(
        44, 43, 'Interface area and recovery of reference contacts', size=28, bold=True
    )
    text(
        44,
        74,
        'Three TIM homodimers   /   Fixed chain assignment shown   /   Both assignments used for classification',
        size=16,
    )
    for x, kind, tag in [
        (54, 'near', 'Near'),
        (180, 'intermediate', 'Intermediate'),
        (387, 'discordant', 'Discordant'),
        (575, 'separated', 'Selected separation controls'),
    ]:
        mark(x, 110, kind, tag)
        text(x + 16, 116, tag)
    xml.append(
        '<text transform="translate(31 317) rotate(-90)" text-anchor="middle">Reference contacts recovered (%)</text>'
    )
    for left, kind, title in [
        (98, 'grid', 'Unrelaxed grid'),
        (637, 'relaxed', 'Relaxed models'),
    ]:
        unique = {}
        for path in sorted(folder.glob(f'{kind}-P*.json')):
            for row in json.loads(path.read_bytes()):
                unique.setdefault(row['balls_sha256'], row)
        assert len(unique) == sum(
            r['unique_inputs'] for k, r in panel.items() if k.startswith(kind + '-')
        )
        text(left, 164, title, size=20, bold=True)
        text(left + 455, 164, f'{len(unique)} distinct inputs', anchor='end')
        for y in range(0, 101, 20):
            at = 455 - 2.65 * y
            text(left - 14, at + 5, y, anchor='end', size=14)
            xml.append(f'<path d="M{left} {at} h455" stroke="#ccd6e0"/>')
        for x in range(0, 1801, 300):
            at = left + 455 * x / 1800
            text(at, 480, x, anchor='middle', size=14)
        text(left + 228, 516, 'Interchain contact area (Å²)', anchor='middle', size=16)

        def point(row, area, shape):
            fraction = row['recovered'][0] / row['denominators'][0]
            assert 0 <= area <= 1800 and 0 <= fraction <= 1
            mark(
                left + 455 * area / 1800,
                455 - 265 * fraction,
                shape,
                f'{row["name"]}   {area:.1f} Å²   {fraction:.1%}',
            )

        xml.append('<g opacity="0.78" stroke="white" stroke-width="0.8">')
        for row in unique.values():
            point(row, row['area'], label(row))
        xml.append('</g>')
        if kind == 'relaxed':
            for item in separated:
                key = item['parent']
                row = json.loads((folder / f'{key}-selection.json').read_bytes())
                point(row, item['area'], 'separated')
    xml.append('</g></svg>')
    return '\n'.join(xml)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    print(figure(parser.parse_args().folder))
