import { useEffect, useRef, useState } from 'react'
import axios from 'axios'
import smile from './assets/mascot/01-smile.png'
import curious from './assets/mascot/02-curious.png'
import analyzing from './assets/mascot/03-analyzing.png'
import discussing from './assets/mascot/04-discussing.png'
import concluding from './assets/mascot/05-concluding.png'
import './App.css'

const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8001').replace(/\/$/, '')
const mascotSequence = [smile, curious, analyzing, discussing, concluding]

function Icon({ name, size = 19 }) {
  const common = { width: size, height: size, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', strokeWidth: 1.65, strokeLinecap: 'round', strokeLinejoin: 'round', 'aria-hidden': true }
  const paths = {
    home: <><path d="m3 10 9-7 9 7"/><path d="M5 9v11h14V9M9 20v-6h6v6"/></>,
    chat: <><path d="M20 11.5a7.5 7.5 0 0 1-7.5 7.5H6l-3 2v-9.5A7.5 7.5 0 0 1 10.5 4h2A7.5 7.5 0 0 1 20 11.5Z"/><path d="M8 11h8M8 14h5"/></>,
    file: <><path d="M6 3h8l4 4v14H6z"/><path d="M14 3v5h5M9 13h6M9 17h6"/></>,
    history: <><path d="M3 12a9 9 0 1 0 2.6-6.4L3 8"/><path d="M3 3v5h5M12 7v5l3 2"/></>,
    settings: <><circle cx="12" cy="12" r="3"/><path d="m19.4 15 .1.1 1.1 1.9-1.8 1.8-1.9-1.1-.2.1-2.1.9-.5 2.2h-2.6l-.5-2.2-2.1-.9-.2-.1-1.9 1.1-1.8-1.8 1.1-1.9-.1-.2-.9-2.1L3 12.3V9.7l2.2-.5.9-2.1.1-.2-1.1-1.9 1.8-1.8 1.9 1.1.2-.1 2.1-.9.5-2.2h2.6l.5 2.2 2.1.9.2.1 1.9-1.1 1.8 1.8-1.1 1.9.1.2.9 2.1 2.2.5v2.6l-2.2.5z" transform="translate(0 1) scale(.9)"/></>,
    plus: <><path d="M12 5v14M5 12h14"/></>,
    send: <><path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></>,
    paperclip: <><path d="m8 12.5 7.8-7.8a3 3 0 0 1 4.2 4.2L9.4 19.5a5 5 0 0 1-7.1-7.1L13 1.7"/></>,
    menu: <><path d="M4 7h16M4 12h16M4 17h16"/></>,
  }
  return <svg {...common}>{paths[name] || paths.chat}</svg>
}

function Intro({ onComplete }) {
  const [stage, setStage] = useState(0)
  const [showBrand, setShowBrand] = useState(false)
  const [lineDrawn, setLineDrawn] = useState(false)
  const [leaving, setLeaving] = useState(false)

  useEffect(() => {
    const timers = []
    mascotSequence.forEach((_, index) => timers.push(setTimeout(() => setStage(index + 1), 450 + index * 850)))
    timers.push(setTimeout(() => setShowBrand(true), 4800))
    timers.push(setTimeout(() => setLineDrawn(true), 5350))
    timers.push(setTimeout(() => setLeaving(true), 6900))
    timers.push(setTimeout(onComplete, 7650))
    return () => timers.forEach(clearTimeout)
  }, [onComplete])

  return (
    <div className={`intro-screen ${leaving ? 'intro-leaving' : ''}`}>
      <div className="intro-orb orb-one" /><div className="intro-orb orb-two" />
      <div className="intro-content">
        <div className="mascot-stage" aria-label="MULTI-MIND mascot animation">
          {stage > 0 && <img key={stage} className="intro-mascot" src={mascotSequence[stage - 1]} alt="Mascot AI companion" />}
        </div>
        <div className={`intro-brand ${showBrand ? 'brand-visible' : ''}`}>
          <div className="intro-wordmark">MULTI-MIND</div>
          <div className={`intro-line ${lineDrawn ? 'line-visible' : ''}`} />
        </div>
      </div>
      <button className="skip-intro" onClick={onComplete}>Skip intro</button>
    </div>
  )
}


const CITATION_GROUP_RE = /\[(?=[^\]]*\bS\d+)\s*S\d+(?:\s*,\s*p\.?\s*\d+)?(?:\s*;\s*S\d+(?:\s*,\s*p\.?\s*\d+)?)*\s*\]/gi
const SOURCE_ID_RE = /\bS\d+\b/gi

function renderInline(text) {
  // Hide inline citation groups; SourceReferences renders them once at the end.
  const cleanText = String(text || '').replace(CITATION_GROUP_RE, '').replace(/[ \t]{2,}/g, ' ').trim()
  return cleanText.split(/(\*\*[^*]+\*\*)/g).map((part, index) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={index}>{part.slice(2, -2)}</strong>
    }
    return part
  })
}

function SourceReferences({ text, sources = [] }) {
  const usedIds = [...new Set((String(text || '').match(SOURCE_ID_RE) || []).map((id) => id.toUpperCase()))]
  const sourceMap = new Map((sources || []).map((source) => [String(source.source_id || '').toUpperCase(), source]))
  const uniqueSources = [...new Map(usedIds.map((id) => {
    const source = sourceMap.get(id)
    if (!source) return null
    const key = `${source.doc_name || 'Source document'}::${source.page_number || '?'}`
    return [key, source]
  }).filter(Boolean)).values()]
  if (!uniqueSources.length) return null
  return <div className="source-references"><span className="source-references-label">Sources</span>{uniqueSources.map((source, index) => {
    const documentName = (source.doc_name || 'Source document').replace(/\.pdf$/i, '')
    return <details className="inline-source" key={`${documentName}-${source.page_number}-${index}`}>
      <summary title={`Open source: ${source.doc_name || 'Document'}, page ${source.page_number || '?'}`}>
        ({documentName}, p. {source.page_number || '?'})
      </summary>
      <span className="inline-source-excerpt">{source.text || 'No excerpt available.'}</span>
    </details>
  })}</div>
}

function FormattedAnswer({ text, sources = [] }) {
  const lines = String(text || '').replace(/\r/g, '').split('\n')
  const blocks = []
  let paragraph = []
  let list = []
  const isTableRow = (line) => /^\|.*\|$/.test(line.trim())
  const isTableDivider = (line) => /^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?$/.test(line.trim())
  const cells = (line) => line.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((cell) => cell.trim())
  const flushParagraph = () => { if (paragraph.length) { blocks.push(<p key={`p-${blocks.length}`}>{renderInline(paragraph.join(' '))}</p>); paragraph = [] } }
  const flushList = () => { if (list.length) { blocks.push(<ul key={`ul-${blocks.length}`}>{list.map((item, i) => <li key={i}>{renderInline(item)}</li>)}</ul>); list = [] } }
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i].trim()
    if (!line) { flushParagraph(); flushList(); continue }
    if (isTableRow(line) && i + 1 < lines.length && isTableDivider(lines[i + 1])) {
      flushParagraph(); flushList()
      const headers = cells(line); i += 2
      const rows = []
      while (i < lines.length && isTableRow(lines[i])) { rows.push(cells(lines[i])); i++ }
      i--
      blocks.push(<div className="answer-table-wrap" key={`table-${blocks.length}`}><table className="answer-table"><thead><tr>{headers.map((cell, j) => <th key={j}>{renderInline(cell)}</th>)}</tr></thead><tbody>{rows.map((row, ri) => <tr key={ri}>{headers.map((_, ci) => <td key={ci}>{renderInline(row[ci] || '')}</td>)}</tr>)}</tbody></table></div>)
      continue
    }
    const heading = line.match(/^(#{1,3})\s+(.+)$/)
    const bullet = line.match(/^[-*•]\s+(.+)$/)
    if (heading) { flushParagraph(); flushList(); blocks.push(<h3 key={`h-${blocks.length}`}>{renderInline(heading[2])}</h3>) }
    else if (bullet) { flushParagraph(); list.push(bullet[1]) }
    else if (/^\d+[.)]\s+/.test(line)) { flushParagraph(); list.push(line.replace(/^\d+[.)]\s+/, '')) }
    else { flushList(); paragraph.push(line) }
  }
  flushParagraph(); flushList()
  return <div className="formatted-answer">{blocks}</div>
}

function ResultView({ result }) {
  const synthesis = result?.final_synthesis
  const sources = result?.shared_evidence?.documents || []
  return (
    <div className="result-view">
      {synthesis ? <>
        <div className="result-conclusion"><FormattedAnswer text={synthesis.conclusion} sources={sources}/></div>
        {synthesis.key_considerations?.length > 0 && <section className="result-section"><h3>Key considerations</h3><ul>{synthesis.key_considerations.map((item, i) => <li key={i}>{renderInline(item)}</li>)}</ul></section>}
        {synthesis.recommendation && <section className="result-section"><h3>Recommendation</h3><p>{renderInline(synthesis.recommendation)}</p></section>}
        {synthesis.next_steps?.length > 0 && <section className="result-section"><h3>Next steps</h3><ol>{synthesis.next_steps.map((item, i) => <li key={i}>{renderInline(item)}</li>)}</ol></section>}
        <SourceReferences text={[synthesis.conclusion, ...(synthesis.key_considerations || []), synthesis.recommendation || '', ...(synthesis.next_steps || [])].join(' ')} sources={sources}/>
      </> : <div className="result-warning">The analysis returned status: {result?.status || 'unknown'}. {result?.error || 'A complete synthesis was not produced.'}</div>}
      {result?.analysis?.failures && Object.keys(result.analysis.failures).length > 0 && <details className="technical-details"><summary>Agent availability details</summary><pre>{JSON.stringify(result.analysis.failures, null, 2)}</pre></details>}
    </div>
  )
}

function ChatWorkspace() {
  const [prompt, setPrompt] = useState('')
  const [conversationId, setConversationId] = useState(() => {
    const saved = localStorage.getItem('multiMindConversationId')
    if (saved) return saved
    const created = crypto.randomUUID()
    localStorage.setItem('multiMindConversationId', created)
    return created
  })
  const [files, setFiles] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [mobileNav, setMobileNav] = useState(false)
  const fileRef = useRef(null)
  const bottomRef = useRef(null)

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }) }, [result, loading])

  const resetChat = () => { const nextId = crypto.randomUUID(); setConversationId(nextId); localStorage.setItem('multiMindConversationId', nextId); setPrompt(''); setFiles([]); setResult(null); setError(''); if (fileRef.current) fileRef.current.value = '' }


const submit = async (event) => {
  event.preventDefault();

  const submittedPrompt = prompt.trim();

  if (!submittedPrompt || loading) return;

  const submittedFiles = files;

  // Start submission
  setError('');
  setResult(null);
  setLoading(true);

  // Clear the composer immediately
  setPrompt('');
  setFiles([]);

  if (fileRef.current) {
    fileRef.current.value = '';
  }

  try {
    let response;

    if (submittedFiles.length > 0) {
      const form = new FormData();

      form.append('original_input', submittedPrompt);
      form.append('context', '{}');
      form.append('conversation_id', conversationId);
      submittedFiles.forEach((selectedFile) => form.append('files', selectedFile));

      response = await axios.post(
        `${API_BASE}/api/decision/with-document`,
        form,
        { timeout: 180000 }
      );

    } else {
      response = await axios.post(
        `${API_BASE}/api/decision`,
        {
          original_input: submittedPrompt,
          context: {},
          conversation_id: conversationId
        },
        { timeout: 180000 }
      );
    }

    // Keep the server-issued conversation ID stable across refreshes.
    if (response.data.conversation_id) { setConversationId(response.data.conversation_id); localStorage.setItem('multiMindConversationId', response.data.conversation_id) }

    // Display the submitted question and response
    setResult({
      question: submittedPrompt,
      data: response.data
    });

  } catch (err) {
    const detail = err.response?.data?.detail;

    setError(
      typeof detail === 'string'
        ? detail
        : 'Could not reach MULTI-MIND. Check that the FastAPI server is running on port 8001, then try again.'
    );

    // Restore the prompt if the request fails
    setPrompt(submittedPrompt);
    setFiles(submittedFiles);

  } finally {
    setLoading(false);
  }
};


  return (
    <div className="chat-app">
      <aside className={`chat-sidebar ${mobileNav ? 'nav-open' : ''}`}>
        <div className="sidebar-topline">
          <div className="mini-brand">
            <span className="mini-brand-mark">
              <img src={smile} alt="MULTI-MIND mascot" />
            </span>
            <span>MULTI-MIND</span>
           </div>
           <button
             className="icon-button mobile-menu"
             onClick={() => setMobileNav(false)}
             aria-label="Close menu"
          >
            ×
            </button>
          </div>
        <button className="new-chat-button" onClick={resetChat}><Icon name="plus" size={17}/> <span>New conversation</span></button>
        <div className="nav-caption">WORKSPACE</div>
        <nav className="side-nav">
          <button className="side-nav-item active"><Icon name="chat"/><span>Chat</span></button>
          <button className="side-nav-item" onClick={() => { setError('Previous sessions are not connected yet.'); setMobileNav(false) }}><Icon name="history"/><span>Previous sessions</span></button>
          <button className="side-nav-item" onClick={() => fileRef.current?.click()}><Icon name="file"/><span>Documents</span></button>
        </nav>
        <div className="sidebar-bottom"><div className="sidebar-mascot"><img src={smile} alt="MULTI-MIND mascot"/><div><strong>Ready when you are</strong><span>Your thinking companion</span></div></div><button className="side-nav-item settings-item" onClick={() => setError('Settings will be available in a future update.')}><Icon name="settings"/><span>Settings</span></button></div>
      </aside>
      {mobileNav && <button className="nav-scrim" aria-label="Close navigation" onClick={() => setMobileNav(false)} />}
      <main className="chat-main">
        <header className="chat-topbar"><button className="icon-button mobile-menu top-menu" onClick={() => setMobileNav(true)} aria-label="Open menu"><Icon name="menu"/></button><div className="breadcrumb">Workspace <span>/</span> <strong>New conversation</strong></div><div className="connection-state"><i/> AI workspace</div></header>
        <div className={`conversation-area ${result || loading ? 'has-response' : ''}`}>
          {!result && !loading ? <div className="welcome-message"><div className="welcome-mascot"><img src={smile} alt="Smiling Mascot AI companion"/></div><div className="welcome-title">Better decisions begin<br/>with <em>different minds.</em></div><p>What's on your mind today?</p></div> : <div className="message-thread">
            {result && <><div className="user-message"><div className="user-avatar" aria-label="You"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="3.5"/><path d="M5 20c.7-3.5 3.2-5.3 7-5.3s6.3 1.8 7 5.3"/></svg></div><div className="message-bubble">{result.question}{(result.data.document?.filenames || (result.data.document?.filename ? [result.data.document.filename] : [])).map((name) => <div className="attached-file" key={name}><Icon name="file" size={14}/>{name}</div>)}</div></div><div className="assistant-message"><div className="assistant-avatar"><img src={smile} alt=""/></div><div className="assistant-content"><div className="assistant-label">Mascot</div><ResultView result={result.data}/></div></div></>}
            {loading && <div className="assistant-message"><div className="assistant-avatar"><img src={analyzing} alt=""/></div><div className="assistant-content"><div className="assistant-label">Mascot</div><div className="thinking-card"><span className="thinking-dots"><i/><i/><i/></span><strong>Thinking it through...</strong><p>Gathering perspectives and preparing a collective response.</p></div></div></div>}
            <div ref={bottomRef}/>
          </div>}
        </div>
        <div className="composer-wrap">
          {error && <div className="composer-error">{error}<button onClick={() => setError('')}>Dismiss</button></div>}
          {files.length > 0 && <div className="file-chip-list">{files.map((selectedFile, index) => <div className="file-chip" key={`${selectedFile.name}-${index}`}><Icon name="file" size={14}/><span>{selectedFile.name}</span><button type="button" aria-label={`Remove ${selectedFile.name}`} onClick={() => setFiles((current) => current.filter((_, i) => i !== index))}>×</button></div>)}</div>}
          <form className="composer" onSubmit={submit}>
            <textarea value={prompt} onChange={(e) => setPrompt(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); submit(e) } }} placeholder="Ask Mascot anything..." rows={1} disabled={loading}/>
            <div className="composer-tools"><div className="composer-left"><button type="button" className="attach-button" onClick={() => fileRef.current?.click()} aria-label="Attach a PDF"><Icon name="paperclip" size={17}/><span>Attach PDF</span></button><input ref={fileRef} type="file" accept=".pdf,application/pdf" multiple hidden onChange={(e) => { const chosen = Array.from(e.target.files || []); setFiles((current) => [...current, ...chosen].filter((item, index, all) => all.findIndex((candidate) => candidate.name === item.name && candidate.size === item.size && candidate.lastModified === item.lastModified) === index).slice(0, 5)); e.target.value = ''; }}/><span className="composer-hint">Enter to send · Shift + Enter for a new line</span></div><button className="send-button" type="submit" disabled={loading || !prompt.trim()} aria-label="Send message"><Icon name="send" size={17}/></button></div>
          </form>
          <div className="disclaimer">MULTI-MIND can make mistakes. Review important information before acting.</div>
        </div>
      </main>
    </div>
  )
}

export default function App() {
  const [introDone, setIntroDone] = useState(() => sessionStorage.getItem('multiMindIntroSeen') === 'yes')
  const finishIntro = () => { sessionStorage.setItem('multiMindIntroSeen', 'yes'); setIntroDone(true) }
  return introDone ? <ChatWorkspace/> : <Intro onComplete={finishIntro}/> 
}
