"""Typeset the census from its saved outputs. Run at the distribution root."""
import ast
import csv
from collections import Counter
from pathlib import Path

evidence = Path(__file__).resolve().parents[1]/'evidence'
with (evidence/'cover/coverage.csv').open() as src:
    coverage = {r['check']:int(r['cases']) for r in csv.DictReader(src)}
small = lambda key: coverage['cover_new_first/'+key]
four = [small('L_'+str(e)) for e in (1,-1,2,-2)]
large = {}
for line in (evidence/'sieve/finite.txt').read_text().splitlines():
    key, value = line.rsplit(' ', 1)
    large[key] = int(value)
with (evidence/'sieve/outside.csv').open() as src:
    outside = list(csv.DictReader(src))
signs = Counter('band' if r['selection']=='band' else r['selection'].split('/')[3] for r in outside)
steps = sum(int(r['k'])*int(r['n']) for r in outside)
assert (evidence/'sieve/tour.txt').read_text().strip() == f'{len(outside)} tours, {steps} single physical steps'
values = dict(AllBases=large['total'], Outside=len(outside), UpperSmall=small('U'),
              LowerSmall=sum(four), NaturalSmall=small('old_natural'),
              SmallBases=sum(four)+small('U')+small('old_natural'),
              FourCounts=', '.join(f'{n:,}' for n in four),
              OldSmall=sum(v for k,v in coverage.items() if k.startswith('cover_old_first/old_')),
              AddUpper=coverage['cover_old_first/U'],
              AddLower=sum(v for k,v in coverage.items() if k.startswith('cover_old_first/L_')),
              UpperLarge=large['U'], NaturalLarge=large['natural'],
              FourLarge=large['L(1,2)'], DivLarge=large['L(div)'],
              SwitchM=large['M'], SwitchT=large['T'], ShortLarge=large['short'],
              TailLarge=large['tail'], BandCount=signs['band'], DivCount=signs['1']+signs['-1'],
              PosCount=signs['1'], NegCount=signs['-1'], TotalSteps=steps)
prime = (evidence/'prime/verification.txt').read_text().splitlines()
minimal = next(line for line in prime if line.startswith('minimal {'))
family_record, cycle_record = minimal.removeprefix('minimal ').split(' s:cycles ')
families = ast.literal_eval(family_record)
cycles_at = dict(ast.literal_eval(cycle_record))
width = ', '.join(str(cycles_at[s]) for s, *_ in families['width'])
half = ', '.join(str(cycles_at[s]) for s, *_ in families['half'])
trials = [line for line in prime if line.startswith('m/M0 ')]
counts = {tuple(row[2] for row in ast.literal_eval(line.split('cycles) ')[1].split(' half ')[0]))
          for line in trials}
(sequence_counts,) = counts
minimum = next(line for line in prime if line.startswith('target_bases '))
values.update(SequenceCounts=', '.join(map(str, sequence_counts)), MinimumWidths=width,
              MinimumHalf=half, MinimalityBases=int(minimum.split()[1]))
for name, value in values.items():
    display = f'{value:,}' if isinstance(value,int) else value
    print(r'\newcommand{'+chr(92)+name+'}{'+display+'}')
