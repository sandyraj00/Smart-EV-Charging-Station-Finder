let allStations = [], map, markers = [], userPosition = null;
const $ = id => document.getElementById(id);
function initMap() {
  map = L.map('map').setView([8.22, 77.36], 10);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map);
}
function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function distanceKm(a,b,c,d) {
  const rad = x => x*Math.PI/180, R=6371;
  const x=rad(c-a), y=rad(d-b);
  const h=Math.sin(x/2)**2+Math.cos(rad(a))*Math.cos(rad(c))*Math.sin(y/2)**2;
  return 2*R*Math.asin(Math.sqrt(h));
}
function render() {
  const q=$('searchInput').value.toLowerCase(), status=$('statusFilter').value, charger=$('chargerFilter').value;
  const filtered=allStations.filter(s =>
    (s.name+' '+s.address+' '+s.charger).toLowerCase().includes(q) &&
    (!status || s.status===status) && (!charger || s.charger===charger));
  $('resultCount').textContent=filtered.length+' results';
  $('totalCount').textContent=allStations.length;
  $('availableCount').textContent=allStations.filter(s=>s.status==='Available').length;
  $('fastCount').textContent=allStations.filter(s=>Number(s.power_kw)>=30).length;
  $('stationList').innerHTML=filtered.length ? filtered.map(s=>{
    const dist=userPosition ? distanceKm(userPosition.lat,userPosition.lng,s.lat,s.lng).toFixed(1)+' km away' : s.charger+' connector';
    return `<article class="station-item" data-id="${s.id}"><div class="station-item-head"><div><h3>${escapeHtml(s.name)}</h3><p>${escapeHtml(s.address)}</p></div><span class="status ${escapeHtml(s.status)}">${escapeHtml(s.status)}</span></div><div class="station-meta"><span>⚡ <b>${s.power_kw} kW</b></span><span>${escapeHtml(s.charger)}</span><span>${dist}</span></div><div class="station-meta"><span>₹${s.price}/kWh · ${escapeHtml(s.hours)}</span></div></article>`;
  }).join('') : '<div class="loading">No matching stations. Try another search.</div>';
  markers.forEach(m=>map.removeLayer(m)); markers=[];
  filtered.forEach(s=>{
    const m=L.marker([s.lat,s.lng]).addTo(map).bindPopup(`<b>${escapeHtml(s.name)}</b><br>${escapeHtml(s.status)} · ${s.power_kw} kW<br>${escapeHtml(s.charger)}<br><small>Demonstration data</small>`);
    markers.push(m);
  });
  document.querySelectorAll('.station-item').forEach(el=>el.addEventListener('click',()=>{
    const s=filtered.find(x=>x.id===Number(el.dataset.id));
    if(s){map.setView([s.lat,s.lng],14);const marker=markers[filtered.indexOf(s)];if(marker)marker.openPopup();}
  }));
}
async function loadStations(){
  try{const r=await fetch('/api/stations');if(!r.ok)throw new Error();allStations=await r.json();render();}
  catch(e){$('stationList').innerHTML='<div class="loading">Could not load stations. Refresh the page.</div>';}
}
$('searchInput').addEventListener('input',render);
$('statusFilter').addEventListener('change',render);
$('chargerFilter').addEventListener('change',render);
$('locateBtn').addEventListener('click',()=>{
  if(!navigator.geolocation){alert('Location is not supported by this browser.');return;}
  navigator.geolocation.getCurrentPosition(pos=>{
    userPosition={lat:pos.coords.latitude,lng:pos.coords.longitude};
    map.setView([userPosition.lat,userPosition.lng],12);
    L.circleMarker([userPosition.lat,userPosition.lng],{radius:8,color:'#146f50',fillColor:'#20a879',fillOpacity:.9}).addTo(map).bindPopup('Your approximate device location').openPopup();
    render();
  },()=>alert('Location permission was not granted. You can still search stations.'));
});
initMap();loadStations();
