const menu=document.querySelector('.pager details')
document.addEventListener('click',e=>{if(!menu.contains(e.target)||e.target.closest('a'))menu.open=false})
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.open){menu.open=false;menu.querySelector('summary').focus()}})
const modal=document.querySelector('dialog'),zoom=modal.querySelector('.zoom'),screenImage=zoom.querySelector('img'),counter=modal.querySelector('output'),book=document.querySelector('.book'),selector=book?.querySelector('select'),pictures=[...document.querySelectorAll('main img:not(.idea img)')]
let at=0,total=book?31:pictures.length
function update(n){
 at=(n+total)%total
 if(book){
  selector.value=String(at+1)
  pictures[0].src='paginas/'+(at+1)+'.webp'
  pictures[0].alt=selector.selectedOptions[0].text
  book.querySelector('[data-prev]').disabled=!at
  book.querySelector('[data-next]').disabled=at===30
  book.querySelector('a').href=pictures[0].src
 }
 if(modal.open){
  const image=pictures[book?0:at]
  screenImage.src=image.src;screenImage.alt=image.alt
  zoom.classList.remove('large');zoom.scrollTo(0,0)
  counter.value=(at+1)+' / '+total
 }
}
if(book){
 selector.onchange=()=>update(+selector.value-1)
 book.querySelector('[data-prev]').onclick=()=>update(at-1)
 book.querySelector('[data-next]').onclick=()=>update(at+1)
 update(0)
}
pictures.forEach((img,i)=>{
 let a=img.closest('a')
 if(!a){a=document.createElement('a');a.href=img.src;a.setAttribute('aria-label',img.alt);img.replaceWith(a);a.appendChild(img)}
 a.addEventListener('click',e=>{
  if(e.ctrlKey||e.metaKey||e.shiftKey)return
  e.preventDefault();modal.showModal();update(book?at:i)
 })
})
modal.querySelector('[data-prev]').onclick=()=>update(at-1)
modal.querySelector('[data-next]').onclick=()=>update(at+1)
modal.querySelector('[data-close]').onclick=()=>modal.close()
modal.querySelector('[data-zoom]').onclick=screenImage.onclick=()=>zoom.classList.toggle('large')
modal.addEventListener('keydown',e=>{if(e.key==='ArrowRight')update(at+1);if(e.key==='ArrowLeft')update(at-1)})
modal.onclick=e=>{if(e.target===modal)modal.close()}
function openSection(){
 const target=document.getElementById(location.hash.slice(1))
 const parent=target?.closest('.manual details')
 if(parent){parent.open=true;target.scrollIntoView()}
}
openSection();window.addEventListener('hashchange',openSection)
document.querySelectorAll('[data-atlas]').forEach(link=>link.onclick=e=>{
 if(e.ctrlKey||e.metaKey||e.shiftKey)return
 e.preventDefault()
 const frame=document.querySelector('.frame')
 frame.src=link.href
 document.querySelector('#interactivo').scrollIntoView()
})
document.querySelectorAll('.chapters a').forEach(a=>a.onclick=()=>{document.querySelector(a.hash).open=true})
