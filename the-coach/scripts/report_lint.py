#!/usr/bin/env python3
import sys
s=open(sys.argv[1],encoding='utf-8').read()
assert s.index('Respuesta directa') < s.index('<svg')
assert 'http://' not in s and 'https://' not in s
for bad in ['última oportunidad','por qué no me contestas']:
    assert bad not in s.lower()
print('lint ok')
