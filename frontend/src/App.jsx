import { useEffect, useState } from 'react';
import { api } from './services/api';

function Auth({ onSignIn }) {
  const [mode, setMode] = useState('signin');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setError('');
    setMessage('');
    setBusy(true);
    try {
      if (mode === 'signup') {
        await api.signUp(email, password);
        setMode('signin');
        setPassword('');
        setMessage('Account created. Please sign in.');
      } else {
        const result = await api.signIn(email, password);
        onSignIn(result.access_token, email);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function switchMode() {
    setMode(mode === 'signin' ? 'signup' : 'signin');
    setError('');
    setMessage('');
    setPassword('');
  }

  return (
    <main className="auth-wrap">
      <div className="auth-card">
        <div className="brand-mark">§</div>
        <p className="eyebrow">YOUR DOCUMENT RESEARCH COMPANION</p>
        <h1>Legal Case Assistant</h1>
        <p className="muted">Find the details that matter in your case documents.</p>
        <form onSubmit={submit} className="stack">
          <label>Email<input type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} /></label>
          <label>Password<input type="password" required minLength={12} maxLength={256} autoComplete={mode === 'signin' ? 'current-password' : 'new-password'} value={password} onChange={(e) => setPassword(e.target.value)} /></label>
          {mode === 'signup' && <small>Use at least 12 characters.</small>}
          {error && <p className="notice error" role="alert">{error}</p>}
          {message && <p className="notice success" role="status">{message}</p>}
          <button disabled={busy}>{busy ? 'Please wait…' : mode === 'signin' ? 'Sign in' : 'Create account'}</button>
        </form>
        <p className="auth-switch">{mode === 'signin' ? 'New here?' : 'Already have an account?'} <button className="link" type="button" onClick={switchMode}>{mode === 'signin' ? 'Create an account' : 'Sign in'}</button></p>
      </div>
    </main>
  );
}

function Workspace({ token, email, onSignOut }) {
  const [documents, setDocuments] = useState([]);
  const [question, setQuestion] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [uploading, setUploading] = useState(false);
  const [asking, setAsking] = useState(false);

  useEffect(() => {
    let active = true;
    api.documents(token).then((data) => { if (active) setDocuments(data); }).catch((err) => { if (active) setError(err.message); });
    return () => { active = false; };
  }, [token]);

  async function upload(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    event.target.value = '';
    setError('');
    setUploading(true);
    try {
      const document = await api.upload(token, file);
      setDocuments((previous) => [document, ...previous]);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  }

  async function ask(event) {
    event.preventDefault();
    if (!question.trim()) return;
    setError('');
    setResult(null);
    setAsking(true);
    try {
      setResult(await api.ask(token, question.trim()));
    } catch (err) {
      setError(err.message);
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar"><div className="brand"><span className="brand-mark small">§</span><strong>Legal Case Assistant</strong></div><div className="account"><span>{email}</span><button className="secondary" onClick={onSignOut}>Sign out</button></div></header>
      <main className="workspace">
        <div className="intro"><p className="eyebrow">YOUR RESEARCH WORKSPACE</p><h1>Find the details, faster.</h1><p className="muted">Upload a case document and search for relevant passages with page references.</p></div>
        {error && <p className="notice error" role="alert">{error}</p>}
        <div className="grid">
          <section className="panel documents"><div className="section-heading"><div><h2>Case documents</h2><p className="muted">Your private document library</p></div><span className="count">{documents.length}</span></div>
            <label className={`upload ${uploading ? 'disabled' : ''}`}><span className="upload-icon">↑</span><strong>{uploading ? 'Uploading…' : 'Upload a PDF'}</strong><span>Text-based PDF, up to 10 MB</span><input type="file" accept="application/pdf,.pdf" disabled={uploading} onChange={upload} /></label>
            {documents.length === 0 ? <p className="empty">No documents uploaded yet.</p> : <ul className="document-list">{documents.map((doc) => <li key={doc.id}><span className="file-icon">PDF</span><span>{doc.filename}</span></li>)}</ul>}
          </section>
          <section className="panel search"><div className="section-heading"><div><h2>Ask your documents</h2><p className="muted">Search across the documents you upload</p></div></div>
            <form onSubmit={ask} className="stack"><label htmlFor="question">Your question</label><textarea id="question" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="e.g. When was the delivery delayed?" maxLength={1000} rows={4} required /><button disabled={asking || !question.trim()}>{asking ? 'Searching…' : 'Get an answer'}</button></form>
            <p className="hint">Note: Answers can contain mistakes; verify the sources.</p>
            {result && <div className="results" aria-live="polite"><h3>Search results</h3><p>{result.answer}</p>{result.sources.map((source, index) => <article className="source" key={`${source.document_id}-${source.page}-${index}`}><div className="source-title"><strong>{source.filename}</strong><span>Page {source.page}</span></div><p>{source.excerpt}</p></article>)}</div>}
          </section>
        </div>
        <p className="footer-note">Document text is sent to OpenAI for search. Always check original documents.</p>
      </main>
    </div>
  );
}

export default function App() {
  const [session, setSession] = useState(null);
  return session ? <Workspace token={session.token} email={session.email} onSignOut={() => setSession(null)} /> : <Auth onSignIn={(token, email) => setSession({ token, email })} />;
}
