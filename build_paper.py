"""Run from the repository root with Pandoc, XeLaTeX and pdfpages installed."""
import re
import subprocess
from pathlib import Path


def paper(source):
    supplements = {}

    def internal(match):
        label, name = match.groups()
        assert Path(f'docs/{name}.pdf').is_file(), name
        supplements[name] = rf'\includepdf[pages=-,link=true,linkname={name}]{{docs/{name}.pdf}}'
        return rf'\hyperlink{{{name}.1}}{{{label}}}'

    source = re.sub(r'\[([^]]+)\]\(([a-z-]+)\.md\)', internal, source)
    source = re.sub(r'(?m)^(?=We resampled the four|### (?:3\.1|4\.2)|## (?:4|[6-9]|1[0-5])\.)',
                    r'\\newpage\n', source)
    widths = {'paired-decisions': 65, 'uncertainty': 86, 'chart-trial': 91, 'stagger': 82}
    source = re.sub(r'\]\(([a-z-]+)\.png\)',
                    lambda m: m[0]+'{width=%d%%}' % widths.get(m[1], 90), source)
    return source+'\n\n'+'\n'.join(supplements.values())+'\n'


if __name__ == '__main__':
    md = Path('docs/change-paper.md')
    subprocess.run(['pandoc', '-f', 'markdown-implicit_figures', '--resource-path=docs',
                    '-V', r'header-includes=\usepackage{pdfpages}', '-V', 'geometry:margin=0.72in',
                    '-V', 'colorlinks=true', '-V', 'urlcolor=teal', '-V', 'linkcolor=teal',
                    '-V', 'fontsize=10pt', '-V', 'papersize=letter', '--pdf-engine=xelatex',
                    '-o', str(md.with_suffix('.pdf'))], input=paper(md.read_text()), text=True, check=True)
