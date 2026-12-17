import React, {useState} from 'react';
import {createRoot} from 'react-dom/client';
import './style.css';
async function post(path, body) {
  const response = await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  if(!response.ok) throw new Error('Request failed (HTTP '+response.status+').');
  return response.json();
}
function App(){
  const [question,setQuestion]=useState(''),[result,setResult]=useState(null),[error,setError]=useState(''),[busy,setBusy]=useState(false),[notice,setNotice]=useState('');
  const [pdf,setPdf]=useState(null);
  const [doc,setDoc]=useState({id:'',title:'',text:''});
  async function run(event,action){event.preventDefault();setBusy(true);setError('');setNotice('');setResult(null);try{await action();}catch(e){setError(e.message)}finally{setBusy(false)}}
  return <><header>Document workspace <small>SYNTHETIC LAB</small></header><main><h1>Enterprise knowledge assistant</h1><p>Ask questions about synthetic policies and inspect the supporting passages.</p>
  <section><h2>Ask a question</h2><form onSubmit={e=>run(e,async()=>setResult(await post('answer',{question})))}><label htmlFor="question">Question</label><textarea id="question" required maxLength={500} value={question} onChange={e=>setQuestion(e.target.value)} placeholder="What role does Prometheus require?"/><button disabled={busy||!question.trim()}>Ask assistant</button></form></section>
  <section aria-live="polite"><h2>Answer</h2>{busy?<p>Processing…</p>:result?<><p>{result.answer}</p><small>{result.method}{result.abstained?' · Insufficient evidence':''}</small><h3>Sources</h3>{result.citations.map((c,i)=><article key={c.source+'-'+c.chunk}><strong>[{c.citation??i+1}] {c.title}</strong><small>Source: {c.source} · Chunk {c.chunk} · Similarity {c.score}</small><p>{c.excerpt}</p></article>)}</>:<p>No answer yet.</p>}{error&&<p role="alert">{error}</p>}{notice&&<p>{notice}</p>}</section>
  <section><h2>Index a synthetic document</h2><form onSubmit={e=>run(e,async()=>{if(pdf){const data=new FormData();data.append('id',doc.id);data.append('title',doc.title);data.append('file',pdf);const response=await fetch('/api/documents/pdf',{method:'POST',body:data});if(!response.ok)throw new Error('PDF upload failed (HTTP '+response.status+').');setPdf(null);document.getElementById('pdf-file').value='';}else{await post('documents',doc);}setNotice('Document indexed.');setDoc({id:'',title:'',text:''})})}><label htmlFor="pdf-file">PDF file (optional, maximum 2 MB)</label><input id="pdf-file" type="file" accept="application/pdf,.pdf" onChange={e=>{const file=e.target.files[0];if(file&&file.size>2000000){setError('PDF exceeds 2 MB.');e.target.value='';setPdf(null)}else{setError('');setPdf(file||null)}}}/>{(pdf?['id','title']:['id','title','text']).map(k=><label key={k}>{k}{k==='text'?<textarea required maxLength={20000} value={doc[k]} onChange={e=>setDoc({...doc,[k]:e.target.value})}/>:<input required pattern={k==='id'?'[a-z0-9][a-z0-9-]{0,63}':undefined} maxLength={k==='id'?64:120} value={doc[k]} onChange={e=>setDoc({...doc,[k]:e.target.value})}/>}</label>)}<button disabled={busy}>Index document</button></form></section></main></>
}
createRoot(document.getElementById('root')).render(<App/>);
