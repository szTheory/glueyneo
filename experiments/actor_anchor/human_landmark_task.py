"""Local preparation/UI only. No guest execution, uploads or acceptance oracle."""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import random
import re
import secrets
import struct
import time
import zlib

HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 320, 224


def png(rgb):
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    rows = b''.join(b'\0' + rgb[y*WIDTH*3:(y+1)*WIDTH*3] for y in range(HEIGHT))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, 2, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


def validate_png(data):
    if len(data) > 1024*1024 or data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('PNG bound/signature')
    cursor = 8
    while cursor < len(data):
        size = int.from_bytes(data[cursor:cursor+4], 'big')
        part = data[cursor+4:cursor+8+size]
        if cursor+12+size > len(data) or zlib.crc32(part) != int.from_bytes(data[cursor+8+size:cursor+12+size], 'big'):
            raise ValueError('PNG chunk')
        cursor += 12+size
    if cursor != len(data) or data[12:16] != b'IHDR' or struct.unpack('>II', data[16:24]) != (WIDTH, HEIGHT):
        raise ValueError('PNG dimensions')


def controls():
    result = []
    for kind in ('figure', 'art_offset', 'empty', 'occluded', 'two_unmarked'):
        image = bytearray(bytes((18, 24, 35)) * WIDTH * HEIGHT)
        def box(x0, y0, x1, y1, color):
            for y in range(y0, y1+1):
                for x in range(x0, x1+1):
                    at = (y*WIDTH+x)*3; image[at:at+3] = bytes(color)
        truth = []
        centers = [] if kind == 'empty' else ([100, 220] if kind == 'two_unmarked' else [160])
        for x in centers:
            dx, dy = (6, -4) if kind == 'art_offset' else (0, 0)
            box(x-8+dx, 65+dy, x+8+dx, 81+dy, (240, 199, 120))
            box(x-12, 86, x+12, 122, (72, 180, 112))
            box(x-12, 121, x+12, 125, (156, 102, 55))
            box(x-11, 126, x-3, 154, (90, 120, 210));box(x+3, 126, x+11, 154, (90, 120, 210))
            box(x-15, 154, x-2, 157, (235, 235, 220));box(x+2, 154, x+15, 159, (235, 235, 220))
            box(x-24, 89, x-13, 115, (240, 199, 120));box(x+13, 89, x+24, 115, (240, 199, 120))
            truth.append({'toy_anchor':[x,123], 'head_center':[x+dx,73+dy], 'pelvis_midline':None if kind=='occluded' else [x,123],
                          'lowest_visible_sole':[[x+8,159],[x+9,159]], 'identity':'unknown', 'occluded':kind=='occluded'})
        if kind == 'occluded':box(130,110,190,137,(80,75,70))
        result.append((kind,png(image),truth))
    return result


def prepare(output, inputs=None, ui_test=False):
    output.mkdir(parents=True, exist_ok=False)
    task=output/'task';(task/'images').mkdir(parents=True)
    rng=random.SystemRandom();items=[];pool_identity=None
    if not ui_test:
        pool_bytes=inputs.read_bytes();captures=json.loads(pool_bytes);pool_identity={'sha256':hashlib.sha256(pool_bytes).hexdigest(),'count':len(captures),'selection':'uniform SystemRandom sample without replacement; before labels'}
        if not isinstance(captures,list) or len(captures)<4:raise ValueError('capture pool')
        selected=rng.sample(captures,4)
        for cap in selected:
            data=Path(cap['path']).read_bytes();validate_png(data)
            if hashlib.sha256(data).hexdigest()!=cap['sha256']:raise ValueError('capture identity')
            items.append({'kind':'retained','bytes':data,'source':cap})
        original=rng.choice(items)
        repeat=dict(original);repeat['kind']='hidden_repeat';items.append(repeat)
    for name,data,truth in controls():items.append({'kind':'toy_'+name,'bytes':data,'truth':truth})
    rng.shuffle(items);manifest={'version':1,'task_id':secrets.token_hex(8),'purpose':'automated_ui_test' if ui_test else 'single_human_pilot',
        'protocol':'visible_landmarks_v1','images':[]};private=[]
    for item in items:
        identity=secrets.token_hex(8);data=item.pop('bytes');(task/'images'/(identity+'.png')).write_bytes(data)
        manifest['images'].append({'id':identity,'width':WIDTH,'height':HEIGHT,'path':'images/'+identity+'.png'})
        private.append({'id':identity,**item,'sha256':hashlib.sha256(data).hexdigest()})
    protocol=(HERE/'HUMAN-LANDMARK-PROTOCOL.md').read_bytes()
    (output/'protocol-preregistration.md').write_bytes(protocol)
    (task/'protocol.txt').write_bytes(protocol)
    manifest['protocol_sha256']=hashlib.sha256(protocol).hexdigest()
    (task/'ui').mkdir();manifest['interface_sha256']={}
    for name in ('human_landmark.html','human_landmark.js'):
        data=(HERE/name).read_bytes();(task/'ui'/name).write_bytes(data)
        manifest['interface_sha256'][name]=hashlib.sha256(data).hexdigest()
    (task/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (output/'private-map.json').write_text(json.dumps({'created_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        'protocol_sha256':hashlib.sha256(protocol).hexdigest(),'eligible_pool':pool_identity,'items':private},indent=2)+'\n')
    return manifest


def allowed_asset(task, relative):
    if relative=='manifest.json':return task/'manifest.json','application/json'
    assets={'':'human_landmark.html','app.js':'human_landmark.js'}
    if relative in assets:return task/'ui'/assets[relative], 'text/html' if relative=='' else 'text/javascript'
    if relative=='protocol.txt':return task/'protocol.txt','text/plain'
    names={r['path'] for r in json.loads((task/'manifest.json').read_text())['images']}
    if re.fullmatch(r'images/[0-9a-f]{16}\.png',relative) and relative in names:
        path=task/relative
        if path.resolve().parent==(task/'images').resolve():return path,'image/png'
    return None


def serve(task, port, receipt):
    token=secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            prefix='/'+token+'/'
            if self.headers.get('Host')!=f'127.0.0.1:{self.server.server_port}' or not self.path.startswith(prefix):
                self.send_error(404);return
            asset=allowed_asset(task,self.path[len(prefix):])
            if asset is None:self.send_error(404);return
            path,kind=asset;data=path.read_bytes();self.send_response(200)
            self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer')
            self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(data)
        def do_POST(self):self.send_error(405)
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    url=f'http://127.0.0.1:{server.server_port}/{token}/'
    receipt.write_text(json.dumps({'url':url,'port':server.server_port,'pid':os.getpid(),'scope':'loopback capture-only; no label uploads'},indent=2)+'\n')
    print('Local task server ready; access URL retained privately.',flush=True)
    try:server.serve_forever()
    finally:server.server_close()


if __name__=='__main__':
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
    make=sub.add_parser('prepare');make.add_argument('--output',type=Path,required=True);make.add_argument('--inputs',type=Path);make.add_argument('--ui-test',action='store_true')
    run=sub.add_parser('serve');run.add_argument('--task',type=Path,required=True);run.add_argument('--port',type=int,default=0);run.add_argument('--receipt',type=Path,required=True)
    args=p.parse_args()
    if args.command=='prepare':print('Prepared images:',len(prepare(args.output,args.inputs,args.ui_test)['images']))
    else:serve(args.task,args.port,args.receipt)
