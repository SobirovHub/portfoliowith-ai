import React, { useState, useEffect } from 'react'
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const INIT = import.meta.env.VITE_INIT_DATA || 'dev:12345:Ali'

export default function App() {
  const [me, setMe] = useState(null)
  const [regions, setRegions] = useState([])
  const [balance, setBalance] = useState({})
  const [home, setHome] = useState(null)
  const headers = { 'X-Init-Data': INIT }

  useEffect(() => {
    fetch(API+'/regions').then(r=>r.json()).then(setRegions)
    fetch(API+'/me', {headers}).then(r=>r.json()).then(setMe)
    fetch(API+'/balance', {headers}).then(r=>r.json()).then(setBalance)
    fetch(API+'/home', {headers}).then(r=>r.json()).then(setHome)
  }, [])

  const collect = () => fetch(API+'/home/collect', {method:'POST', headers}).then(()=>fetch(API+'/balance',{headers}).then(r=>r.json()).then(setBalance))
  const upgrade = () => fetch(API+'/home/upgrade', {method:'POST', headers}).then(r=>r.json()).then(()=>fetch(API+'/home',{headers}).then(r=>r.json()).then(setHome))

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