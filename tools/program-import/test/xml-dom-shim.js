// Test-only DOM adapter: uses Python standard-library XML parser in Node.
// Production reader uses browser DOMParser. This is NOT shipped to the app.
import {spawnSync} from 'node:child_process';
class Element {
 constructor(data,parent=null){this.tag=data.tag;this.localName=data.tag.split('}').at(-1);this.attrs=data.attrs;this.textContent=data.text;this.parentElement=parent;this.children=data.children.map(x=>new Element(x,this))}
 getAttribute(k){return this.attrs[k]??null}
 getAttributeNS(ns,k){return this.attrs['{'+ns+'}'+k]??null}
 getElementsByTagNameNS(ns,name){return this.children.flatMap(x=>[...(x.localName===name?[x]:[]),...x.getElementsByTagNameNS(ns,name)])}
 getElementsByTagName(name){return this.getElementsByTagNameNS('*',name)}
}
globalThis.DOMParser=class{
 parseFromString(xml){let p=spawnSync('python3',['-c',`import sys,json,xml.etree.ElementTree as E
def tree(x): return {'tag':x.tag,'attrs':x.attrib,'text':''.join(x.itertext()),'children':[tree(c) for c in x]}
print(json.dumps(tree(E.fromstring(sys.stdin.read()))))`],{input:xml,encoding:'utf8',maxBuffer:32*1024*1024});
 if(p.status!==0)return new Element({tag:'document',attrs:{},text:'',children:[{tag:'parsererror',attrs:{},text:'',children:[]}]});
 return new Element({tag:'document',attrs:{},text:'',children:[JSON.parse(p.stdout)]})}
}
