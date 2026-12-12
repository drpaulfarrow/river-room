import asyncio,sys
from playwright.async_api import async_playwright
import os
PEERJS=os.environ.get('PEERJS','node_modules/peerjs/dist/peerjs.min.js')
INIT="""
(()=>{let P;Object.defineProperty(window,'Peer',{configurable:true,get(){return P},set(v){P=class extends v{constructor(a,b){const o={host:'127.0.0.1',port:9000,path:'/',secure:false,config:{iceServers:[]}};if(typeof a==='string')super(a,o);else super(o)}}}});
window.__pcs=0;const R=window.RTCPeerConnection;window.RTCPeerConnection=function(...a){window.__pcs++;return new R(...a)};window.RTCPeerConnection.prototype=R.prototype;window.RTCPeerConnection.generateCertificate=R.generateCertificate;})();
"""
VID="""()=>[...document.querySelectorAll('.seat video')].filter(v=>!v.classList.contains('mine')&&v.srcObject).map(v=>({id:v.srcObject.id,w:v.videoWidth,hidden:v.classList.contains('audioOnly'),a:v.srcObject.getAudioTracks().length,vt:v.srcObject.getVideoTracks().length}))"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--no-proxy-server'])
        pages=[];errs=[]
        async def mk(name):
            c=await b.new_context(viewport={'width':420,'height':800})
            await c.add_init_script(INIT)
            pg=await c.new_page()
            pg.on('console',lambda m: errs.append(name+' console: '+m.text) if m.type in('error','warning') else None);pg.on('pageerror',lambda e:errs.append(name+': '+str(e)))
            async def r(route):
                u=route.request.url
                if 'peerjs.min.js' in u: await route.fulfill(path=PEERJS,content_type='application/javascript',headers={'access-control-allow-origin':'*'})
                elif u.startswith('http://127.0.0.1') or u.startswith('ws'): await route.continue_()
                else: await route.abort()
            await pg.route('**/*',r)
            pages.append(pg);return pg
        host=await mk('host')
        await host.goto('http://127.0.0.1:8000/index.html')
        await host.fill('#nameIn','Host');await host.click('#createBtn')
        await host.wait_for_timeout(2500)
        url=host.url;print('net:',await host.inner_text('#net') if await host.is_visible('#net') else 'ok')
        gs=[]
        for n in ['Ann','Bob']:
            g=await mk(n);await g.goto(url);await g.fill('#nameIn',n);await g.click('#joinBtn')
            await host.wait_for_selector('#admitBar:not([hidden])',timeout=15000)
            await host.click('#admitYes');await g.wait_for_timeout(1500);gs.append(g)
        ann,bob=gs
        print('seats host sees:',await host.locator('.seat').count(),'pcs',[await x.evaluate('window.__pcs') for x in pages])
        # Ann turns camera on
        await ann.click('#camBtn');await ann.wait_for_timeout(5000)
        for nm,pg in [('host',host),('bob',bob),('ann',ann)]: print('after ann cam on',nm,await pg.evaluate(VID))
        pcs1=[await x.evaluate('window.__pcs') for x in pages];print('pcs',pcs1)
        ids1=await host.evaluate(VID)
        # Ann toggles mic on, cam off, cam on: must not redial
        await ann.click('#micBtn');await ann.wait_for_timeout(1500)
        await ann.click('#camBtn');await ann.wait_for_timeout(1500)
        print('ann cam off, host sees',await host.evaluate(VID))
        await ann.click('#camBtn');await ann.wait_for_timeout(3000)
        ids2=await host.evaluate(VID);print('ann cam back on, host sees',ids2)
        pcs2=[await x.evaluate('window.__pcs') for x in pages];print('pcs',pcs2,'no redial:',pcs1==pcs2,'same stream:',[x['id'] for x in ids1]==[x['id'] for x in ids2])
        # everyone on: expect 3 media links total (one per pair)
        await host.click('#camBtn');await bob.click('#micBtn');await host.wait_for_timeout(5000)
        for nm,pg in [('host',host),('bob',bob),('ann',ann)]: print('all on',nm,await pg.evaluate(VID))
        print('pcs final',[await x.evaluate('window.__pcs') for x in pages])
        print('errors',errs)
        await b.close()
asyncio.run(main())
