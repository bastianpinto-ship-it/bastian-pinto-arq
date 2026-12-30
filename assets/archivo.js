const gallery=document.querySelector('.grid'),choices=[...document.querySelectorAll('.filters a')],buttons=[...document.querySelectorAll('.views button')]
function view(i){
 gallery.classList.toggle('list',i===1)
 buttons.forEach((b,n)=>b.setAttribute('aria-pressed',String(i===n)))
 try{sessionStorage.setItem('archivo-layout',String(i))}catch{}
}
function filter(){
 const hash=location.hash.slice(1)
 const key=choices.some(a=>a.hash==='#'+hash)?hash:hash==='investigacion'?'articulos':'todos'
 choices.forEach(a=>{if(a.hash==='#'+key)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current')})
 for(const card of gallery.children)card.hidden=key!=='todos'&&card.dataset.kind!==key
}
buttons.forEach((b,n)=>b.onclick=()=>view(n))
choices.forEach(a=>a.addEventListener('click',()=>window.scrollTo(0,0)))
window.addEventListener('hashchange',filter)
window.addEventListener('pageshow',()=>{filter();try{view(Number(sessionStorage.getItem('archivo-layout')))}catch{}})
let initial=0
try{initial=Number(sessionStorage.getItem('archivo-layout'))}catch{}
view(initial);filter()