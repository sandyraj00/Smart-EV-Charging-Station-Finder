const form=document.getElementById('stationForm'), msg=document.getElementById('formMessage');
form.addEventListener('submit',async e=>{
  e.preventDefault();msg.textContent='Saving…';
  const f=new FormData(form), data=Object.fromEntries(f.entries());
  ['lat','lng','power_kw','price'].forEach(k=>data[k]=Number(data[k]));
  try{
    const r=await fetch('/api/stations',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    const result=await r.json();
    if(!r.ok)throw new Error(result.error||'Could not save station.');
    msg.textContent='Station added successfully. Open the explorer to view it.';form.reset();
  }catch(err){msg.textContent=err.message;}
});
