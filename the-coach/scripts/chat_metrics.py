#!/usr/bin/env python3
import argparse,csv,html,json,re,statistics
from collections import Counter,defaultdict
from datetime import datetime

def parse(path):
    msgs=[]
    for line in open(path,encoding='utf-8',errors='ignore'):
        line=line.strip()
        if not line: continue
        m=re.match(r'(?:\[?(\d{1,2}/\d{1,2}/\d{2,4})[ ,]+(\d{1,2}:\d{2}(?::\d{2})?)\]?[ -]*)?([^:]{1,40}):\s*(.*)',line)
        if m:
            date,time,speaker,text=m.groups()
            ts=None
            if date and time:
                for fmt in ('%d/%m/%Y %H:%M','%d/%m/%y %H:%M','%m/%d/%Y %H:%M','%d/%m/%Y %H:%M:%S'):
                    try: ts=datetime.strptime(f'{date} {time}',fmt); break
                    except: pass
            msgs.append({'speaker':speaker.strip(),'text':text,'ts':ts.isoformat() if ts else None})
    return msgs

def redact(s):
    s=re.sub(r'[\w.+-]+@[\w-]+\.[\w.]+','[email]',s)
    s=re.sub(r'\+?\d[\d\s-]{7,}\d','[phone]',s)
    return s

def metrics(msgs):
    speakers=[]
    for m in msgs:
        if m['speaker'] not in speakers: speakers.append(m['speaker'])
    labels={s:chr(65+i) for i,s in enumerate(speakers[:2])}
    data={}
    for s in speakers[:2]:
        own=[m for m in msgs if m['speaker']==s]
        words=[len(m['text'].split()) for m in own]
        data[labels[s]]={'messages':len(own),'words':sum(words),'median_words':statistics.median(words) if words else 0,'questions':sum('?' in m['text'] or '¿' in m['text'] for m in own),'question_ratio':round(sum('?' in m['text'] for m in own)/max(len(own),1),2)}
    total_words=sum(v['words'] for v in data.values()) or 1
    for v in data.values(): v['word_share']=round(v['words']/total_words,2)
    streak=max_streak=0; last=None
    for m in msgs:
        streak=streak+1 if m['speaker']==last else 1; last=m['speaker']; max_streak=max(max_streak,streak)
    return {'total_messages':len(msgs),'speakers':data,'max_same_speaker_streak':max_streak,'sufficient':len(msgs)>=30 and all(v['messages']>=8 for v in data.values())}

def bar(label,value,maxv=1,color='#2563eb'):
    w=max(2,int(420*value/maxv)) if maxv else 2
    return f'<div class="row"><span>{html.escape(label)}</span><svg width="440" height="22"><rect width="{w}" height="18" rx="4" fill="{color}"/></svg><b>{value}</b></div>'

def report(met,msgs,question='¿Cómo hago que se interese en mí?'):
    a=met['speakers'].get('A',{}); b=met['speakers'].get('B',{})
    flags=[]
    if a.get('word_share',0)>.65: flags.append('Inversión desbalanceada: A carga la conversación.')
    if a.get('question_ratio',0)>=.5 and b.get('question_ratio',1)<=.15: flags.append('Modo entrevista: A pregunta, B responde corto.')
    if met['max_same_speaker_streak']>=3: flags.append('Racha de mensajes sin respuesta: bajar insistencia.')
    if not flags: flags.append('Sin flags fuertes: patrón relativamente equilibrado.')
    strategy='Escuchar, empatía, rapport. Invitación concreta con salida fácil. Si hay evasión repetida, pausa y salida digna.'
    rows=''.join(bar(k+' word share',v.get('word_share',0),1,'#16a34a' if k=='A' else '#9333ea')+bar(k+' question ratio',v.get('question_ratio',0),1,'#f59e0b') for k,v in met['speakers'].items())
    excerpts=''.join(f'<li>{html.escape(redact(m["text"][:140]))}</li>' for m in msgs[-6:])
    return f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>The Coach</title><style>body{{font-family:system-ui;background:#0f172a;color:#e2e8f0;max-width:900px;margin:40px auto;padding:24px}}.card{{background:#1e293b;border-radius:16px;padding:20px;margin:16px 0}}.row{{display:grid;grid-template-columns:150px 440px 60px;gap:12px;align-items:center;margin:8px 0}}h1{{font-size:42px}}small{{color:#94a3b8}}</style><h1>The Coach</h1><small>Reporte de patrones de conversación. No perfila personalidad ni predice interés.</small><div class="card"><h2>Respuesta directa</h2><p><b>Pregunta:</b> {html.escape(question)}</p><p>Lectura: interés tibio a real según reciprocidad observable; no es probabilidad. Errores a evitar: interrogatorio, sobreexplicación, insistencia. Siguiente mensaje: 1) específico y ligero, 2) compartir + pregunta abierta, 3) invitación concreta con salida fácil. Plan: rapport -> reciprocidad -> tensión ligera -> invitación. Salida: si evade dos veces o dice no, cerrar con dignidad.</p></div><div class="card"><h2>Resumen</h2><p>Mensajes: {met['total_messages']} · Muestra suficiente: {met['sufficient']} · Racha máxima: {met['max_same_speaker_streak']}</p>{rows}</div><div class="card"><h2>Patrones detectados</h2><ul>{''.join('<li>'+html.escape(f)+'</li>' for f in flags)}</ul></div><div class="card"><h2>Puntos a abordar</h2><ul><li>Balancear esfuerzo e iniciación.</li><li>Compartir antes de preguntar más.</li><li>Disclosure gradual, profundidad pareja.</li><li>Invitación concreta, salida fácil.</li></ul></div><div class="card"><h2>Estrategia</h2><p>{strategy}</p></div><div class="card"><h2>Extractos redactados</h2><ul>{excerpts}</ul></div></html>'''

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('chat'); ap.add_argument('--html',default='report.html'); ap.add_argument('--json',default='metrics.json'); ap.add_argument('--question',default='¿Cómo hago que se interese en mí?'); a=ap.parse_args()
    msgs=parse(a.chat); met=metrics(msgs)
    open(a.json,'w').write(json.dumps(met,indent=2,ensure_ascii=False))
    open(a.html,'w').write(report(met,msgs,a.question))
    print(json.dumps(met,indent=2,ensure_ascii=False))
