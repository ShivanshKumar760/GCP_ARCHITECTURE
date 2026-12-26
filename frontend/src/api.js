const API_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/,"");
const TOKEN_KEY = "notes_token";
const USER_KEY = "notes_user";

export function getToken() {
    try{
        return localStorage.getItem(TOKEN_KEY);
    }catch{
        return null;
    }
}

export function getSavedUser(){
    try{
        return JSON.parse(localStorage.getItem(USER_KEY) || "null");
    }catch{
        return null;
    }
}

function saveSession(token,user){
    try{
        localStorage.setItem(TOKEN_KEY,token);
        localStorage.setItem(USER_KEY,JSON.stringify(user));
    }
    catch{
        /*storage unavailable : the user will simpley have to log in again next time */
    }
}

export function clearSession(){
    try{
        localStorage.removeItem(TOKEN_KEY);
        localStorage.removeItem(USER_KEY);
    }
    catch{
        //ignore
    }
}

let onUnauthorized = () => {};
export function setUnauthorizedHandler(fn){
    onUnauthorized = fn;
}

function messageFrom(body,status){
    if (body && typeof body  === "object") {
        if (typeof body.detail === "string") return body.detail;
        const parts = Object.entries(body).flatMap(([field,msgs])=>
        (Array.isArray(msgs) ? msgs : [msgs]).map((m)=>(field==="non_field_errors" ? m: `${field}:${m}`))
    );
    if (parts.length) return parts.join(" ");
    }
    return `Request failed (${status})`;
}

async function request(path,{method="GET",body,auth=true}={}) {
    const headers = {};
    if (body!==undefined) headers["Content-Type"]="application/json";
    const token = getToken();
    if (auth && token) headers.Authorization = `Bearer ${token}`;

    let response;

    try{
        response = await fetch(`${API_URL}${path}`,{
            method,
            headers,
            body: body === undefined ? undefined : JSON.stringify(body),
        });
    }catch{
        throw new Error("Can't reach the server.Check your connection and try again.");
    }

    if (response.status === 204) return null;
    const data = await response.json().catch(()=> null);

    if(!response.ok){
        if(response.status === 401 && auth) onUnauthorized();
        throw new Error(messageFrom(data,response.status));
    }

    return data;
}

export async function register(username,password) {
    const data = await request("/api/auth/register/",{method:"POST",body:{username,password},auth:false});
    return login(username,password);
}

export async function login(username,password) {
    const data = await request("/api/auth/login/",{method:"POST",body:{username,password},auth:false});
    saveSession(data.access_token,data.user);
    return data.user;
}

export const listNotes = () => request("/api/notes/");
export const createNote = (note) => request("/api/notes/",{method:"POST",body:note});
export const updateNote = (id,note) => request(`/api/notes/${id}/`,{method:"PATCH",body:note});
export const deleteNote = (id) => request(`/api/notes/${id}/`,{method:"DELETE"});