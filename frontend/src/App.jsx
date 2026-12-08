import React, { useState, useEffect } from 'react'
const API = import.meta.env.VITE_API_URL || ''
const INIT = import.meta.env.VITE_INIT_DATA || ''

export default function App() {
  const [initData, setInitData] = useState(INIT)
  const [name, setName] = useState('')
  const [me, setMe] = useState(null)
  const [regions, setRegions] = useState([])
  const [balance, setBalance] = useState({})
  const [home, setHome] = useState(null)
  const headers = initData ? { 'X-Init-Data': initData } : {}

  const login = async () => {
    const r = await fetch(API+'/auth/web-login?name='+encodeURIComponent(name), {method:'POST'})
    const d = await r.json()
    setInitData(d.init_data)
  }

  useEffect(() => {
    if (!initData) return
    fetch(API+'/regions').then(r=>r.json()).then(setRegions)
    fetch(API+'/me', {headers:{'X-Init-Data':initData}}).then(r=>r.json()).then(setMe)
    fetch(API+'/balance', {headers:{'X-Init-Data':initData}}).then(r=>r.json()).then(setBalance)
    fetch(API+'/home', {headers:{'X-Init-Data':initData}}).then(r=>r.json()).then(setHome)
  }, [initData])

  if (!initData) {
    return (
      <div style={{fontFamily:'sans-serif',padding:16}}>
        <h1>O'zbekona Uy</h1>
        <input placeholder="Ismingiz" value={name} onChange={e=>setName(e.target.value)} />
        <button onClick={login}>Kirish</button>
      </div>
    )
  }

  const collect = () => fetch(API+'/home/collect', {method:'POST', headers:{'X-Init-Data':initData}}).then(()=>fetch(API+'/balance',{headers:{'X-Init-Data':initData}}).then(r=>r.json()).then(setBalance))
  const upgrade = () => fetch(API+'/home/upgrade', {method:'POST', headers:{'X-Init-Data':initData}}).then(r=>r.json()).then(()=>fetch(API+'/home',{headers:{'X-Init-Data':initData}}).then(r=>r.json()).then(setHome))

  return (
    <div style={{fontFamily:'sans-serif',padding:16}}>
      <h1>O'zbekona Uy</h1>
      {me && <p>Salom, {me.display_name}!</p>}
      {home && <p>Uy darajasi: {home.tier} | Yog'och: {home.wood} | Oziq: {home.food}</p>}
      <p>Balans: Coin {balance.coin||0} Wood {balance.wood||0} Food {balance.food||0} XP {balance.xp||0}</p>
      <button onClick={collect}>Yig'ish</button>
      <button onClick={upgrade}>Yangilash</button>
      <h3>Viloyatlar</h3>
      <ul>{regions.map(r=><li key={r.id}>{r.name_uz}</li>)}</ul>
    </div>
  )
}