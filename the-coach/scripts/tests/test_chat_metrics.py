import subprocess,sys,json,pathlib
root=pathlib.Path(__file__).resolve().parents[3]
out=subprocess.check_output([sys.executable,str(root/'the-coach/scripts/chat_metrics.py'),str(root/'the-coach/examples/samples/balanced.txt'),'--question','¿Cómo hago que X se interese en mí?','--html','/tmp/the-coach-report.html','--json','/tmp/the-coach-metrics.json'],text=True)
data=json.loads(out)
assert data['total_messages']==36
assert 'Respuesta directa' in open('/tmp/the-coach-report.html').read()
print('ok')
