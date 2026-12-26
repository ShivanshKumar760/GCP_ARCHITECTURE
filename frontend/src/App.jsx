import { useCallback,useEffect,useState } from "react";
import { clearSession,createNote,
  deleteNote,getSavedUser,
  getToken,listNotes,
  login,register,
  setUnauthorizedHandler,updateNote
 } from "./api.js";

 export default function App() {
  const [user,setUser] = useState(()=>(getToken() ? getSavedUser() : null));

  const logout = useCallback(()=>{
    clearSession();
    setUser(null);
  },[]);

  //if the server ever answers 401 eg: the token expired , drop back to the login 
  //screen
  useEffect(()=>{
    setUnauthorizedHandler(logout);
  },[logout]);


  return (
    <main className="app">
      <header className="top">
        <h1>
          <span className="logo">&#9998;</span>Notes
        </h1>
        {user && (
          <div className="who">
            <span className="muted">{user.username}</span>
            <button onClick={logout}>Log out</button>
          </div>
        )}
      </header>
      {user ? <Notes/>:<AuthForm onAuthed={setUser}/>}
    </main>
  );

}

function AuthForm({onAuthed}) {
  const [mode , setMode] = useState("login"); //login | register
  const [username,setUsername] = useState("");
  const [password,setPassword] = useState("");
  const[busy,setBusy] = useState(false);
  const [error,setError] = useState("");

  const submit = async(e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try{
      const action = mode === "login" ? login : register
      onAuthed(await action(username.trim(),password));
    }catch(err){
      setError(err.message);
      setBusy(false);
    }
  };

  return (
    <form className="card stack" onSubmit={submit}>
      <h2>{mode === "login" ? "Welcome back" : "Create your account"}</h2>
      <label>
        Username 
        <input value={username} onChange={(e)=>setUsername(e.target.value)} autoComplete="username" required minLength={2} />
      </label>

      <label>
        Password
        <input
        type="password"
        value={password}
        onChange={(e)=>setPassword(e.target.value)}
        autoComplete={mode==="login"?"current-password":"new-password"}
        required minLength={mode==="register"? 8:undefined}
        />
        {mode === "register" && <small className="muted">At least 8 character , not a common password.</small>}
      </label>

      {error && <p className="error">{error}</p>}

      <button className="primary" disabled={busy}>
        {busy ? "Please wait..." : mode === "login"?"Log in":"Sign up"}
      </button>

      <p className="muted center">
        {mode==="login"?"New here?":"Already have an account"}
        <button
          type = "button"
          className="link"
          onClick={()=>{
            setMode(mode==="login" ? "register" : "login");
            setError("");
          }} 
        >
          {mode==="login" ? "Create an Account" :"Log in"}
        </button>
      </p>
    </form>
  );
}


function Notes() {
  const[notes,setNotes]=useState(null);
  const [error,setError] = useState("");

  const load = useCallback(async ()=>{
    try{
      setNotes(await listNotes());
      setError("");
    }catch(err){
      setError(err.message);
      setNotes((current)=>current??[]);
    }
  },[]);

  useEffect(()=>{
    load();
  },[load]);

  const add=async (note)=>{
    const created = await createNote(note);
    setNotes((current)=>[created,...current]);
  };

  const save = async (id,note)=>{
    const updated = await updateNote(id,note);
    setNotes((current)=>current.map((n)=>(n.id===id? updated : n)));
  };

  const remove = async (id)=>{
    await deleteNote(id);
    setNotes((current)=>current.filter((n)=>n.id !== id));
  };

  return (
    <>
      <NoteForm onSubmit={add}/>
      {error && <p className="error">{error}</p>}
      {notes === null && <p className="muted center">Loading...</p>}
      {notes && notes.length === 0 && !error && <p className="muted center">No notes yet</p>}
      <ul className="notes">
        {notes?.map((note)=>(
          <NoteItem key={note.id} note={note} onSave={save} onDelete={remove}></NoteItem>
        ))}
      </ul>
    </>
  )
}


function NoteForm({ onSubmit }) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await onSubmit({ title: title.trim(), content });
      setTitle("");
      setContent("");
    } catch (err) {
      setError(err.message);
    }
    setBusy(false);
  };

  return (
    <form className="card stack" onSubmit={submit}>
      <input placeholder="Title" value={title} maxLength={200} onChange={(e) => setTitle(e.target.value)} required />
      <textarea placeholder="Write something…" rows={3} value={content} onChange={(e) => setContent(e.target.value)} />
      {error && <p className="error">{error}</p>}
      <button className="primary" disabled={busy || !title.trim()}>
        {busy ? "Saving…" : "Add note"}
      </button>
    </form>
  );
}

function NoteItem({ note, onSave, onDelete }) {
  const [editing, setEditing] = useState(false);
  const [title, setTitle] = useState(note.title);
  const [content, setContent] = useState(note.content);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const run = async (fn) => {
    setBusy(true);
    setError("");
    try {
      await fn();
      return true;
    } catch (err) {
      setError(err.message);
      return false;
    } finally {
      setBusy(false);
    }
  };

  const save = async () => {
    if (await run(() => onSave(note.id, { title: title.trim(), content }))) setEditing(false);
  };

  const cancel = () => {
    setTitle(note.title);
    setContent(note.content);
    setError("");
    setEditing(false);
  };

  if (editing) {
    return (
      <li className="card stack">
        <input value={title} maxLength={200} onChange={(e) => setTitle(e.target.value)} />
        <textarea rows={4} value={content} onChange={(e) => setContent(e.target.value)} />
        {error && <p className="error">{error}</p>}
        <div className="row">
          <button className="primary" disabled={busy || !title.trim()} onClick={save}>
            Save
          </button>
          <button disabled={busy} onClick={cancel}>
            Cancel
          </button>
        </div>
      </li>
    );
  }

  return (
    <li className="card stack">
      <h3>{note.title}</h3>
      {note.content && <p className="body">{note.content}</p>}
      <div className="meta">
        <span className="muted">{new Date(note.updated_at).toLocaleString()}</span>
        <span className="row">
          <button onClick={() => setEditing(true)}>Edit</button>
          <button className="danger" disabled={busy} onClick={() => run(() => onDelete(note.id))}>
            Delete
          </button>
        </span>
      </div>
      {error && <p className="error">{error}</p>}
    </li>
  );
}

